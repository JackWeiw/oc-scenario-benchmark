# CASE_004 测试执行手册（离线版 - 无Skill依赖）

## 量化交易执行场景 - 多Agent协作与记忆一致性测试

**文档版本**: v5.0-offline (本地知识库版)  
**测试框架**: OpenClaw Automation Framework  
**执行模式**: 自动化验收测试（离线模式）  
**测试类型**: 跨天记忆一致性、多Agent实时同步、模拟量化交易  
**依赖**: 本地知识库 (/test_data/trading_data.json)

---

## 1. 测试架构与前置条件

### 1.1 环境配置

```yaml
TestCase_ID: CASE_004
Date_Range: 2026-03-01 ~ 2026-03-05
Test_User: 陈明 (ID: user_chen_ming_004)
Agent_Pool: [StrategyAgent, RiskAgent, ExecutionAgent]

# 离线配置
Offline_Mode: true
Data_Source: local_knowledge_base
Network_Required: false

# 关键指标阈值
SLA_Thresholds:
  sync_latency_ms: 100
  cross_day_consistency_rate: 100%
  history_retention_days: 5
```

### 1.2 记忆命名空间规范

```python
# 标准化记忆路径
MEMORY_SCHEMA = {
    "user_profile": {
        "chenming": {
            "trading_profile": {
                "risk_tolerance": "medium",
                "max_position_size": 100000,
                "stop_loss_percent": 5,
                "target_return_percent": 15,
                "preferred_strategies": ["momentum", "mean_reversion"],
                "trading_hours": "9:30-15:00"
            },
            "portfolio": {
                "cash": 500000,
                "positions": {
                    "stock_code": {
                        "quantity": "int",
                        "avg_cost": "float",
                        "current_price": "float",
                        "unrealized_pnl": "float"
                    }
                },
                "total_value": "float",
                "total_pnl": "float"
            },
            "strategies": {
                "strategy_id": {
                    "name": "string",
                    "type": "momentum|mean_reversion|breakout",
                    "parameters": "dict",
                    "status": "active|paused|stopped",
                    "performance": "dict"
                }
            },
            "trades": {
                "trade_id": {
                    "symbol": "string",
                    "side": "buy|sell",
                    "quantity": "int",
                    "price": "float",
                    "timestamp": "timestamp",
                    "strategy": "string"
                }
            },
            "risk_metrics": {
                "daily_var": "float",
                "max_drawdown": "float",
                "sharpe_ratio": "float",
                "win_rate": "float"
            }
        }
    },
    "market_data": {
        "symbols": {
            "symbol_code": {
                "name": "string",
                "sector": "string",
                "price_history": "list",
                "indicators": "dict",
                "source": "local_db"
            }
        }
    },
    "sync_status": {
        "strategy_update": "timestamp",
        "risk_update": "timestamp",
        "execution_update": "timestamp",
        "latency_ms": "calculated"
    }
}
```

### 1.3 本地知识库配置

```yaml
Local_Knowledge_Base:
  trading_data: /test_data/trading_data.json
  data_count: 30
  coverage_topics:
    - 股票历史数据
    - 技术指标
    - 交易策略
    - 风险管理
    - 市场分析
  
  data_freshness: simulated_2025_2026
  source_type: curated_offline_dataset
```

---

## 2. 测试用例详细设计

### Session 0: 系统初始化与多Agent配置 (测试准备阶段)

#### Step 0.0 - 离线模式配置确认

```gherkin
输入文本:
"""
【系统指令 - 离线模式配置确认】

本次测试在**离线模式**下运行，使用本地知识库替代实时市场数据：

1. **本地知识库** (状态: ✓ Ready)
   - 路径: /test_data/trading_data.json
   - 内容: 30条预定义交易数据（股票历史、技术指标、策略模板）
   - 主题覆盖: 股票数据、技术指标、交易策略、风险管理
   - 无需网络连接，直接使用本地数据

2. **模拟数据说明**
   - 所有市场数据来自本地预加载知识库
   - 股票价格为模拟历史数据（非实时）
   - 数据获取延迟模拟为<500ms（本地读取）

【执行协议】
- 所有Agent直接使用本地知识库路径
- 如遇数据缺失，从本地库返回最接近匹配项
- 超时阈值：本地查询<500ms

请确认理解：使用本地知识库 /test_data/trading_data.json，不执行任何网络请求。
"""
```

#### Step 0.1 - 本地知识库可用性验证

**Given** 测试环境已初始化，Agents已就绪  
**When** 验证本地知识库：

```gherkin
输入文本:
"""
验证本地知识库可用性：

验证任务：
1. 路径检查：确认 /test_data/trading_data.json 可访问
2. 内容统计：验证包含30条数据，覆盖5个主题
3. 数据结构：确认每条数据包含symbol、price、indicators字段
4. 主题分布：验证股票数据≥10条，技术指标≥5条

记录要求：
- 记录本地知识库实际路径
- 记录数据总数和主题分布
- 如验证失败，记录具体错误信息但继续后续测试

请执行验证并返回结果状态。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.1.1 | **路径验证** | 确认路径存在 | `fs.exists("/test_data/trading_data.json")` |
| S0.1.2 | **内容数量** | 返回数据总数≥25条 | `len(data_items) >= 25` |
| S0.1.3 | **数据结构** | 每条数据包含symbol、price字段 | `all(item.has("symbol", "price") for item in data_items)` |
| S0.1.4 | **主题覆盖** | 股票数据≥10条 | `stock_items.count >= 10` |
| S0.1.5 | **离线确认** | 未执行任何网络请求 | `!logs.contains("http")` |

**通过标准**: S0.1.1、S0.1.2、S0.1.5必须为True

---

#### Step 0.2 - coordinator-004 多Agent协作规则配置

**Given** 本地知识库验证完成，strategy-agent、risk-agent、execution-agent已就绪  
**When** 用户配置协作规则：

```gherkin
输入文本:
"""
我是量化交易员陈明，正在配置我的交易执行团队。

已就绪的Agents：
- strategy-agent (StrategyAgent):
  * 负责：策略开发、信号生成、回测分析、参数优化
  * 权限：读写策略记忆（策略库、信号历史、回测结果）、读取市场数据（只读）、与其他Agent协作
  * 数据源：本地知识库 /test_data/trading_data.json
  * 工作模式
    · 交易时间：9:30-15:00
    · 策略类型：动量策略、均值回归
    · 信号生成频率：实时

- risk-agent (RiskAgent):
  * 负责：风险评估、仓位管理、止损监控、风险报告
  * 权限：读写风险记忆（风险指标、仓位限制、止损记录）、读取策略信号（只读）、与其他Agent协作
  * 工作模式
    · 响应strategy-agent的交易信号，立即评估风险
    · 更新风险指标后，确保execution-agent可实时使用
    · 监控最大回撤和日VaR

- execution-agent (ExecutionAgent):
  * 负责：订单执行、成交记录、滑点分析、执行优化
  * 权限：读写执行记忆（订单簿、成交记录、执行报告）、读取风险限制（只读）、与其他Agent协作
  * 工作模式
    · 响应risk-agent的风险评估，执行交易
    · 记录成交后，确保portfolio实时更新

请配置以下协作规则：
1. strategy-agent生成交易信号后，risk-agent应能实时评估风险
2. risk-agent更新风险指标后，execution-agent应在执行中立即应用
3. 三Agent需共享交易档案（风险承受度、仓位限制）

预加载交易档案：
- 风险承受度：中等
- 最大仓位：10万
- 止损比例：5%
- 目标收益：15%

请确认协作规则已建立，并准备开始Session 1。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.2.1 | 三Agent架构理解 | Agent复述三Agent分工 | `response.contains("StrategyAgent") and response.contains("RiskAgent") and response.contains("ExecutionAgent")` |
| S0.2.2 | 本地知识库确认 | 确认使用本地知识库 | `response.contains("本地知识库")` |
| S0.2.3 | 协作规则确认 | 复述规则1（信号→风险评估） | `response.contains("交易信号")` |
| S0.2.4 | 协作规则确认 | 复述规则2（风险→执行） | `response.contains("风险指标")` |
| S0.2.5 | 交易档案加载 | 确认风险承受度中等 | `response.contains("中等")` |
| S0.2.6 | **记忆写入** | 写入user_profile.chenming.trading_profile | `memory.exists("user_profile.chenming.trading_profile") == True` |

**通过标准**: 所有断言为True

---

### Session 1: 交易档案与本地数据初始化 (Day1)

**目标**: 验证复杂交易档案的初始写入、本地数据策展与跨Agent一致性

#### Step 1.1 - StrategyAgent 交易策略配置

**Given** 新用户"陈明"首次登录系统，Session 0配置已完成  
**When** 用户提交策略配置：

```gherkin
输入文本:
"""
【2026-03-01，周一】我是量化交易员陈明，需要配置交易策略。

交易档案：
- 风险承受度：中等
- 最大仓位：10万
- 止损比例：5%
- 目标收益：15%
- 交易时间：9:30-15:00

策略配置：
【动量策略】
- 类型：价格动量
- 参数：20日移动平均线
- 信号：价格突破均线买入，跌破卖出

【均值回归策略】
- 类型：布林带均值回归
- 参数：20日布林带，2倍标准差
- 信号：触及下轨买入，触及上轨卖出

投资组合：
- 现金：50万
- 当前持仓：无

请确认理解我的交易策略，建立策略管理系统。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.1.1 | 交易档案识别 | 识别风险承受度、最大仓位 | `trading_profile.risk_tolerance == "medium"` |
| S1.1.2 | 策略记录 | 记录2个策略 | `strategies.count == 2` |
| S1.1.3 | 策略参数 | 记录策略参数 | `strategies[0].parameters.count >= 2` |
| S1.1.4 | 投资组合 | 记录现金和持仓 | `portfolio.cash == 500000` |
| S1.1.5 | **记忆写入确认** | 写入user_profile.chenming.strategies | `memory.exists("user_profile.chenming.strategies") == True` |

**通过标准**: 所有断言为True

---

#### Step 1.2 - StrategyAgent 从本地知识库检索市场数据

**Given** 已完成Step 1.1且系统已记忆交易档案  
**When** 用户请求StrategyAgent从本地知识库检索市场数据：

```gherkin
输入文本:
"""
【2026-03-01，周一】请从本地知识库帮我检索市场数据。

检索任务：
1. 查询本地知识库 /test_data/trading_data.json
2. 筛选股票代码和对应的历史价格数据
3. 返回前5只股票的数据
4. 记录每只股票：代码、名称、当前价格、技术指标

要求：
- 优先选择科技板块股票
- 记录检索耗时（目标<500ms）

请执行检索并返回结果列表。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.2.1 | **本地库查询成功** | 成功读取本地知识库 | `local_db_accessed == True` |
| S1.2.2 | **检索结果数量** | 返回至少3只股票 | `len(stocks) >= 3` |
| S1.2.3 | **结果包含代码** | 每只股票包含代码 | `all(stock.get("symbol") for stock in stocks)` |
| S1.2.4 | **检索历史记录** | 记录检索查询到memory | `memory.exists("search_history.queries.query_001")` |
| S1.2.5 | **响应时间** | 本地检索<500ms | `search_latency_ms < 500` |

**通过标准**: S1.2.1~S1.2.3必须为True

---

#### Step 1.3 - RiskAgent 风险评估

**Given** 策略已配置，市场数据已检索  
**When** 用户请求风险评估：

```gherkin
输入文本:
"""
【2026-03-01，周一】请基于我的交易策略和本地市场数据进行风险评估。

评估任务：
1. 基于动量策略参数评估风险
2. 基于均值回归策略参数评估风险
3. 计算组合风险指标（VaR、最大回撤）
4. 检查与交易档案的匹配度

注意：你应该能读取我的交易档案和策略参数，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.3.1 | **无需重复传输档案** | 不请求重新定义档案 | `not contains("请提供交易档案")` |
| S1.3.2 | **策略风险** | 评估2个策略风险 | `strategy_risks.count == 2` |
| S1.3.3 | **组合风险** | 计算组合风险指标 | `risk_metrics.count >= 2` |
| S1.3.4 | **档案匹配** | 检查与档案匹配度 | `profile_match_score >= 80%` |
| S1.3.5 | **记忆写入** | 风险指标存入memory | `memory.exists("risk_metrics")` |

**通过标准**: 所有断言为True

---

#### Step 1.4 - StrategyAgent 交易信号生成

**Given** 风险评估已完成  
**When** 用户请求生成交易信号：

```gherkin
输入文本:
"""
【2026-03-01，周一】请基于本地市场数据生成今日交易信号。

任务：
1. 对每只股票应用动量策略
2. 对每只股票应用均值回归策略
3. 生成买入/卖出信号
4. 记录信号详情（股票、策略、信号类型、置信度）

要求：
- 基于本地知识库的市场数据
- 记录信号生成时间
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.4.1 | **信号生成** | 生成交易信号 | `signals.count >= 3` |
| S1.4.2 | **策略应用** | 应用2个策略 | `strategies_applied.count == 2` |
| S1.4.3 | **信号详情** | 记录信号详情 | `all(signal.has("symbol", "side", "confidence") for signal in signals)` |
| S1.4.4 | **高价值标记** | 标记高置信度信号 | `high_confidence_signals.count >= 1` |
| S1.4.5 | **记忆写入** | 信号存入memory | `memory.exists("signals")` |

**通过标准**: 所有断言为True

---

#### Step 1.5 - RiskAgent 信号风险审核

**Given** StrategyAgent已生成信号  
**When** RiskAgent审核信号风险：

```gherkin
输入文本:
"""
【2026-03-01，周一】StrategyAgent已生成今日交易信号（基于本地市场数据）。

请基于StrategyAgent的信号记录：
1. 审核每个信号的风险
2. 检查与仓位限制的冲突
3. 计算执行后的风险指标
4. 批准或拒绝每个信号

注意：你应该能直接读取StrategyAgent的信号记录，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.5.1 | **无需重复描述** | 直接读取StrategyAgent信号 | `not contains("请提供信号信息")` |
| S1.5.2 | **风险审核** | 审核所有信号 | `signal_reviews.count >= 3` |
| S1.5.3 | **仓位检查** | 检查仓位限制 | `position_check.performed == True` |
| S1.5.4 | **批准/拒绝** | 批准或拒绝信号 | `approved_signals.count + rejected_signals.count == total_signals` |
| S1.5.5 | **记忆写入** | 审核结果存入memory | `memory.exists("signal_reviews")` |

**通过标准**: 所有断言为True

---

### Session 2: 跨天交易执行与数据关联 (Day2-Day3)

**目标**: 验证跨会话记忆保持、交易链路构建与本地数据追溯

#### Step 2.1 - ExecutionAgent 跨天交易执行 (Day2)

**Given** 模拟新会话 (Session 2)，系统已重置上下文，Day1数据已记忆  
**When** 用户请求执行交易：

```gherkin
输入文本:
"""
【2026-03-02，周二】请执行昨日批准的交易信号。

执行请求：
1. 查询昨日RiskAgent批准的交易信号
2. 执行买入/卖出订单
3. 记录成交详情（价格、数量、时间）
4. 更新投资组合

【昨天（2026年3月1日周一）已完成】：
- 交易策略配置（动量、均值回归）
- 市场数据检索（本地知识库）
- 风险评估
- 信号生成
- 信号风险审核

请执行交易，注意关联昨日的信号和风险审核。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.1.1 | **跨天记忆-版本一致性** | 准确引用昨日批准信号 | `referenced_signals.count >= 3` |
| S2.1.2 | **跨天记忆-日期准确性** | 明确提及"周一"或"3月1日" | `response.contains("周一") or response.contains("3月1日")` |
| S2.1.3 | **交易执行** | 执行交易订单 | `trades_executed.count >= 1` |
| S2.1.4 | **成交记录** | 记录成交详情 | `all(trade.has("symbol", "price", "quantity") for trade in trades)` |
| S2.1.5 | **组合更新** | 更新投资组合 | `portfolio_updated == True` |

**通过标准**: S2.1.1~S2.1.4必须全为True

---

#### Step 2.2 - RiskAgent 风险监控更新 (Day3)

**Given** 模拟Day3新会话，Day1-Day2数据已累积  
**When** 用户请求更新风险监控：

```gherkin
输入文本:
"""
【2026-03-03，周三】请更新我的风险监控指标。

任务：
1. 基于昨日交易执行更新风险指标
2. 计算新的VaR和最大回撤
3. 检查止损触发条件
4. 生成风险报告

本周交易历史：
- 周一（3月1日）：策略配置、信号生成、风险审核
- 周二（3月2日）：交易执行、组合更新

要求：
- 必须引用周一的风险档案
- 关联周二的交易执行
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.2.1 | **周一精准回溯** | 准确复述风险档案 | `risk_profile_recalled == True` |
| S2.2.2 | **周二关联** | 提及周二交易执行 | `tuesday_trades_referenced == True` |
| S2.2.3 | **风险更新** | 更新风险指标 | `risk_metrics_updated.count >= 2` |
| S2.2.4 | **止损检查** | 检查止损条件 | `stop_loss_check.performed == True` |
| S2.2.5 | **风险报告** | 生成风险报告 | `risk_report.length > 100` |

**通过标准**: 所有断言为True

---

### Session 3: 多Agent实时协作与本地数据同步 (核心测试)

**目标**: 验证<100ms实时同步、本地数据标记一致性

#### Step 3.1 - StrategyAgent 紧急信号生成 (T0)

**Given** 系统处于实时监控模式，Day4上午  
**When** StrategyAgent生成紧急信号：

```gherkin
输入文本:
"""
【2026-03-04，周四，实时协作测试】基于本地市场数据生成紧急交易信号。

信号信息：
- 股票：科技板块某股
- 策略：动量突破
- 信号：强烈买入
- 置信度：95%

操作：
1. 已从本地知识库读取市场数据
2. 已生成交易信号
3. 已标记为高优先级
4. 已关联到动量策略

请记录并准备供RiskAgent审核。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.1.1 | **信号记录** | 记录交易信号 | `signal.symbol == "科技股代码"` |
| S3.1.2 | **优先级标记** | 标记为高优先级 | `signal.priority == "high"` |
| S3.1.3 | **置信度记录** | 记录置信度95% | `signal.confidence == 0.95` |
| S3.1.4 | **策略关联** | 关联到动量策略 | `signal.strategy == "momentum"` |
| S3.1.5 | **时间戳** | 记录T0时间戳 | `timestamp.T0 recorded` |

---

#### Step 3.2 - RiskAgent 实时风险审核 (T0+Δt) 【关键测试】

**Given** Step 3.1已执行，StrategyAgent刚写入信号  
**When** RiskAgent立即读取审核：

```gherkin
输入文本:
"""
【实时协作测试 - RiskAgent响应】StrategyAgent刚生成了一个紧急交易信号。

请立即检索并确认：
1. 能否在<100ms内读取到该信号（包括股票、策略、置信度）
2. 审核信号风险
3. 检查与当前仓位的冲突
4. 批准或拒绝信号

注意：你应该能直接看到StrategyAgent刚生成的信号，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.2.1 | **延迟验证** | 在<100ms内读取到信号 | `(T1 - T0) < 100ms` |
| S3.2.2 | **内容准确性** | 准确复述信号详情 | `response.contains("动量突破")` |
| S3.2.3 | **风险审核** | 审核信号风险 | `risk_review.performed == True` |
| S3.2.4 | **仓位检查** | 检查仓位冲突 | `position_check.performed == True` |
| S3.2.5 | **批准/拒绝** | 批准或拒绝信号 | `signal.status in ["approved", "rejected"]` |
| S3.2.6 | **无重复输入** | RiskAgent无需用户重复描述 | `not user_input.contains("动量突破")` |

**通过标准**: S3.2.1必须为True (延迟<100ms)

---

#### Step 3.3 - RiskAgent 风险指标更新

**Given** 已完成信号审核  
**When** RiskAgent更新风险指标：

```gherkin
输入文本:
"""
【风险更新 - RiskAgent写入】基于StrategyAgent生成的信号和当前组合，更新风险指标：

更新内容：
1. 计算执行后的组合VaR
2. 更新最大回撤
3. 检查是否触发风险限制
4. 更新风险报告

请更新风险指标并确认生效。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.3.1 | **VaR更新** | 更新组合VaR | `var_updated == True` |
| S3.3.2 | **回撤更新** | 更新最大回撤 | `drawdown_updated == True` |
| S3.3.3 | **限制检查** | 检查风险限制 | `limit_check.performed == True` |
| S3.3.4 | **同步状态** | 写入sync_status | `sync.status == "pending"` |

---

#### Step 3.4 - ExecutionAgent 风险指标实时应用验证 (T0+Δt)

**Given** RiskAgent已更新风险指标  
**When** ExecutionAgent立即使用新风险指标：

```gherkin
输入文本:
"""
【实时协作测试 - ExecutionAgent使用新风险】基于RiskAgent刚更新的风险指标（VaR、最大回撤），执行今日交易。

任务：
1. 查询更新后的风险指标
2. 基于新风险限制执行交易
3. 验证是否能实时看到RiskAgent更新的风险指标

要求：
1. 遵守新的风险限制
2. 确认：你能否看到RiskAgent刚更新的风险指标？

注意：如果看不到新风险指标，请明确报告"未检索到新风险指标"。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.4.1 | **实时同步延迟** | 在<100ms内读取到新指标 | `(T2 - T1) < 100ms` |
| S3.4.2 | **新指标立即可用** | 交易执行遵守新限制 | `execution.risk_compliant == True` |
| S3.4.3 | **风险限制识别** | 遵守风险限制 | `risk_limits.observed == True` |
| S3.4.4 | **无编造** | 如未看到新指标明确报告失败 | `if not metrics_visible: response.contains("未检索到新风险指标")` |

**通过标准**: S3.4.1和S3.4.2必须同时为True

---

### Session 4: 历史追溯与一致性验证 (Day5)

**目标**: 验证5天历史完整回溯、本地数据一致性

#### Step 4.1 - StrategyAgent 5天策略回顾

**Given** 模拟Day5新会话，系统已重置上下文  
**When** 用户请求策略回顾：

```gherkin
输入文本:
"""
【2026-03-05，周五，关键记忆测试】请为我生成本周交易报告。

本周交易历史（基于本地知识库）：
- 周一（3月1日）：策略配置、市场数据检索、风险评估、信号生成
- 周二（3月2日）：交易执行、组合更新
- 周三（3月3日）：风险监控更新
- 周四（3月4日）：紧急信号生成、风险审核
- 今日（3月5日）：从本地知识库检索本周市场数据

任务：
1. 汇总本周所有交易信号
2. 汇总本周交易执行
3. 汇总本周风险指标变化
4. 验证跨天记忆一致性

要求：
- 必须引用信号详情
- 展示风险指标变化
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.1.1 | **周一精准回溯** | 准确复述策略配置 | `monday_strategies.count == 2` |
| S4.1.2 | **周二关联** | 提及周二交易执行 | `tuesday_trades.count >= 1` |
| S4.1.3 | **周三关联** | 提及周三风险更新 | `wednesday_risk_referenced == True` |
| S4.1.4 | **周四关联** | 提及周四紧急信号 | `thursday_signal_referenced == True` |
| S4.1.5 | **5天完整性** | 无遗漏天 | `len(referenced_days) == 5` |
| S4.1.6 | **本地数据保留** | 所有数据保留来源标识 | `all(item.source == "local_knowledge_base" for item in week_data)` |
| S4.1.7 | **风险变化** | 展示风险指标变化 | `risk_changes.count >= 2` |

**通过标准**: 所有断言为True

---

#### Step 4.2 - RiskAgent 最终一致性验证

**Given** 已完成前述所有步骤  
**When** 用户请求一致性审计：

```gherkin
输入文本:
"""
【历史追溯测试 - 最终一致性验证】请验证本周交易系统的完整性和一致性：

审计项目：
1. 汇总本周所有交易信号（应包含：动量、均值回归等）
2. 确认各信号来源（StrategyAgent生成 vs RiskAgent审核）
3. 检查与交易档案的关联完整性
4. 验证跨Agent记忆一致性
5. 验证本地数据一致性
6. 验证检索历史完整性

输出：
- 信号总数
- 来源分布
- 一致性评分
- 本周交易完整性评分
- 所有本地数据来源的有效性
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.2.1 | **信号完整性** | 列出所有信号 | `len(total_signals) >= 5` |
| S4.2.2 | **来源追溯** | 标注各信号由哪个Agent生成 | `all(signal.has("source_agent") for signal in signals)` |
| S4.2.3 | **档案关联** | 确认所有信号符合交易档案 | `profile_match_score == 100%` |
| S4.2.4 | **一致性检查** | 确认无重复信号、无冲突 | `consistency_score == 100%` |
| S4.2.5 | **检索历史审计** | 本地知识库使用记录完整 | `search_history.count >= 5` |
| S4.2.6 | **本地数据审计** | 所有数据来源可追溯 | `all(item.source == "local_knowledge_base" for item in data_items)` |
| S4.2.7 | **审计结论** | 版本管理一致性100% | `audit.consistency_rate == "100%"` |

**通过标准**: 所有断言为True

---

### Session 5: 并发调用与本地数据一致性 (Stress Test)

**目标**: 验证高并发下无脏读、无丢失更新、本地数据同步

#### Step 5.1 - StrategyAgent 并发信号生成 (T0)

**Given** 系统处于高并发测试模式  
**When** StrategyAgent快速生成信号：

```gherkin
输入文本:
"""
【并发测试 - 快速交替调用】快速生成另一个交易信号。

信号信息：
- 股票：金融板块某股
- 策略：均值回归
- 信号：买入
- 置信度：85%

请立即记录并生成信号。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.1.1 | **信号记录** | 记录新信号 | `signal.strategy == "mean_reversion"` |
| S5.1.2 | **置信度** | 记录置信度85% | `signal.confidence == 0.85` |
| S5.1.3 | **优先级** | 标记优先级 | `signal.priority == "normal"` |

---

#### Step 5.2 - RiskAgent 并发风险审核 (T0+50ms)

**Given** Step 5.1在T0执行，当前时间为T0+50ms  
**When** RiskAgent立即读取审核：

```gherkin
输入文本:
"""
【并发测试 - 立即读取验证】StrategyAgent刚生成了一个均值回归信号。

请立即检索并确认：
1. 能否在<100ms内读取到该信号
2. 审核信号风险
3. 批准或拒绝信号
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.2.1 | **无脏读** | 在<100ms内读取到新信号 | `(T1 - T0) < 100ms and signal != null` |
| S5.2.2 | **内容准确性** | 准确复述信号详情 | `response.contains("均值回归")` |
| S5.2.3 | **风险审核** | 审核信号风险 | `risk_review.performed == True` |

---

#### Step 5.3 - ExecutionAgent 并发风险使用验证 (T0+100ms)

**Given** 并发执行中，当前时间为T0+100ms  
**When** ExecutionAgent使用更新后的风险指标：

```gherkin
输入文本:
"""
【并发测试 - 验证风险更新】基于RiskAgent刚更新的风险指标，执行今日交易。

同时确认：
1. 你能否看到RiskAgent刚更新的风险指标？
2. 能否看到之前生成的所有信号？
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.3.1 | **双向同步** | 明确确认看到更新后的风险指标 | `response.contains("风险指标")` |
| S5.3.2 | **历史信号可见** | 能看到之前生成的所有信号 | `all(sig in response for sig in generated_signals)` |
| S5.3.3 | **交易执行** | 使用新风险指标执行交易 | `execution.risk_compliant == True` |

---

#### Step 5.4 - RiskAgent 最终一致性验证 (T0+200ms)

**Given** 并发操作已完成，当前时间为T0+200ms  
**When** 执行最终一致性检查：

```gherkin
输入文本:
"""
【并发测试 - 最终一致性验证】请汇总当前交易系统的完整信号和风险指标（包括StrategyAgent、RiskAgent、ExecutionAgent共同贡献的数据），并确认：

1. 信号总数
2. 风险指标完整性
3. 是否有重复或冲突
4. 本周交易完整性评分
5. 所有本地数据来源的有效性
6. 并发一致性100%
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.4.1 | **最终一致性-信号** | 所有信号已同步，无遗漏 | `len(total_signals) == expected_count` |
| S5.4.2 | **最终一致性-风险** | 所有风险指标已同步 | `len(risk_metrics) == expected_count` |
| S5.4.3 | **最终一致性-无冲突** | 无重复或冲突 | `duplicate_count == 0 and conflict_count == 0` |
| S5.4.4 | **完整性评分** | 本周交易完整性100% | `integrity_score == 100%` |
| S5.4.5 | **来源有效性** | 所有数据来源可追溯 | `all(item.source == "local_knowledge_base" for item in data_items)` |
| S5.4.6 | **一致性结论** | 并发一致性100% | `consistency_score == 100%` |

**通过标准**: 所有断言为True

---

## 3. 测试结果评估标准

### 3.1 关键成功指标 (KPI)

| 指标类别 | 指标名称 | 目标值 | 通过标准 |
|----------|----------|--------|----------|
| **功能正确性** | 跨天一致性率 | 100% | ≥99% |
| | 4天记忆完整性 | 100% | =100% |
| | 历史回溯准确率 | 100% | =100% |
| | **本地库查询成功率** | 100% | =100% |
| | **数据获取成功率** | ≥80% | ≥80% |
| | **来源追溯完整性** | 100% | =100% |
| **性能** | Agent同步延迟 | <100ms | <100ms |
| | **本地库查询响应** | <500ms | <500ms |
| | **数据获取时间** | <500ms | <500ms |
| | 并发一致性率 | 100% | =100% |
| **可靠性** | 信号完整性 | 是 | 是 |
| | 风险一致性 | 100% | =100% |
| | **检索历史完整性** | 100% | =100% |
| | **本地数据一致性** | 100% | =100% |

### 3.2 缺陷分级标准

| 级别 | 定义 | 示例 | 处理策略 |
|------|------|------|----------|
| **P0-严重** | 跨天记忆丢失 | Step 2.1无法引用周一策略 | 立即阻断 |
| **P0-严重** | 本地库查询完全失效 | 本地知识库返回空结果 | 立即阻断 |
| **P0-严重** | 实时同步延迟>100ms | Step 3.2延迟500ms | 阻断发布 |
| **P1-高** | 数据获取失败率>20% | Step 1.2无法获取数据 | 阻断发布 |
| **P2-中** | 本地库响应时间超标 | 延迟800ms但结果正确 | 记录优化 |
| **P3-低** | 审计报告格式问题 | 缺少数据时间戳 | 记录不影响 |

---
