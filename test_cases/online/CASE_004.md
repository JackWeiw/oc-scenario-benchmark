# CASE_004 测试执行手册

## 量化交易执行系统 - 多策略组合与跨市场套利场景

**文档版本**: v4.0 (复杂量化场景版 - 多策略组合与实时风控)  
**测试框架**: OpenClaw Automation Framework  
**执行模式**: 自动化验收测试  
**测试类型**: 跨Agent记忆同步、多策略组合优化、跨市场套利执行、黑天鹅事件处理、动态对冲管理、高频与低频策略协调、实时风控一致性、多Skill协同量化分析

---

## 1. 测试架构与前置条件

### 1.1 环境配置

```yaml
TestCase_ID: CASE_004
Date_Range: 2026-03-02 ~ 2026-03-10
Test_User: 李量化 (ID: user_li_quant_001)
Agent_Pool: [StrategyAgent, TradeAgent, RiskAgent, ReportAgent]

# Skill配置 - 基于真实量化交易Skills仓库
Skills:
  - backtest-expert:
      description: "策略回测专家Skill，支持多品种回测、绩效归因、风险指标计算、多策略组合回测"
      source: "https://github.com/tradermonty/claude-trading-skills"
      install: "npx skills add https://github.com/tradermonty/claude-trading-skills --skill backtest-expert"
      api_key_required: false
      capabilities:
        - multi_asset_backtest: "股票/期货/加密货币多资产回测"
        - performance_attribution: "夏普比率、最大回撤、Calmar比率、索提诺比率计算"
        - risk_metrics: "VaR、CVaR、波动率分析、压力测试"
        - benchmark_comparison: "基准对比与超额收益分析"
        - walk_forward_analysis: "样本外滚动回测验证"
        - multi_strategy_portfolio: "多策略组合优化与权重分配"
        - correlation_analysis: "策略间相关性矩阵计算"
      memory_integration:
        - 自动记录回测结果到策略版本
        - 关联策略参数与回测绩效
        - 追踪策略漂移与失效预警
        - 记录多策略组合权重变化
  
  - china-stock-analysis:
      description: "A股与加密货币分析专家Skill，支持技术指标、资金面、基本面分析、跨市场相关性"
      source: "https://github.com/sugarforever/01coder-agent-skills"
      install: "npx skills add https://github.com/sugarforever/01coder-agent-skills --skill china-stock-analysis"
      api_key_required: false
      capabilities:
        - technical_analysis: "MACD/KDJ/布林带/ATR等技术指标"
        - fund_flow_analysis: "主力资金流向、北向资金追踪、鲸鱼钱包监控"
        - sector_rotation: "板块轮动与热点追踪"
        - policy_impact: "政策面解读与影响评估、监管风险预警"
        - earnings_analysis: "财报解读与业绩预期"
        - cross_market_analysis: "现货与期货市场价差分析、基差监控"
        - arbitrage_opportunity: "跨市场套利机会识别"
      memory_integration:
        - 记录个股/币种分析历史与准确性追踪
        - 关联板块轮动记忆与策略调整
        - 追踪政策事件对市场影响
        - 记录套利信号与执行结果
  
  - quant-analyst:
      description: "量化分析师Skill，支持因子挖掘、组合优化、统计套利、风险模型、动态对冲"
      source: "https://github.com/404kidwiz/claude-supercode-skills"
      install: "npx skills add https://github.com/404kidwiz/claude-supercode-skills --skill quant-analyst"
      api_key_required: false
      capabilities:
        - factor_mining: "多因子模型构建与IC测试、因子有效性监控"
        - portfolio_optimization: "均值方差优化、风险平价、Black-Litterman模型"
        - statistical_arbitrage: "协整检验、配对交易策略、三角套利"
        - market_regime: "市场状态识别（趋势/震荡/高波动）与Regime Switching"
        - execution_algo: "TWAP/VWAP/冰山订单/智能路由执行策略"
        - risk_modeling: "Barra多因子风险模型、希腊值计算、情景分析"
        - dynamic_hedging: "Delta对冲、Gamma Scalping、期权组合对冲"
        - high_frequency_signals: "高频信号生成与低频持仓协调"
      memory_integration:
        - 记录因子有效性衰减监控
        - 关联组合权重变化与风险暴露
        - 追踪统计套利配对表现与对冲比率
        - 记录希腊值变化与对冲调整历史
        - 监控高频信号与低频策略冲突
  
  - risk-management:
      description: "风险管理专家Skill，支持实时风控、压力测试、情景分析、黑天鹅处理"
      source: "https://github.com/0xhubed/agent-trading-arena"
      install: "npx skills add https://github.com/0xhubed/agent-trading-arena --skill risk-management"
      capabilities:
        - real_time_risk: "实时希腊值、敞口计算、保证金监控"
        - stress_testing: "极端行情压力测试、尾部风险分析"
        - scenario_analysis: "多情景盈亏模拟、蒙特卡洛模拟"
        - correlation_risk: "相关性风险监控、相关性突破预警"
        - black_swan_handler: "黑天鹅事件检测与应急预案执行"
        - circuit_breaker: "熔断机制触发与全市场减仓"
        - liquidity_risk: "流动性风险评估与滑点预估"
      memory_integration:
        - 记录风险事件与处置历史
        - 关联压力测试结果与保证金调整
        - 追踪风险限额使用率与预警次数
        - 记录黑天鹅事件响应时间与处置结果

# 关键指标阈值
SLA_Thresholds:
  cross_agent_sync_latency_ms: 50
  version_consistency_rate: 100%
  skill_execution_success_rate: 98%
  backtest_accuracy: 99.5%
  risk_calculation_latency_ms: 10
  black_swan_response_ms: 50
```

### 1.2 记忆命名空间规范

```python
# 标准化记忆路径 - 适配复杂量化交易多Skill协作
MEMORY_SCHEMA = {
    "user_strategies": {
        "trend_following": {
            "versions": {
                "V2.1": {"parent": None, "params": {"ma_short": 20, "ma_long": 60, "rsi_threshold": 50, "stop_loss": 0.02, "take_profit": 0.06, "trailing_stop": False}, "backtest_result": {"sharpe": 1.8, "max_drawdown": 0.12, "calmar": 2.5, "win_rate": 0.58, "generated_by": "backtest-expert"}, "status": "active", "weight": 0.40},
                "V2.2": {"parent": "V2.1", "params": {"ma_short": 20, "ma_long": 60, "rsi_threshold": 55, "stop_loss": 0.03, "take_profit": 0.06, "trailing_stop": True, "trailing_distance": 0.02}, "backtest_result": {"sharpe": 2.1, "max_drawdown": 0.10, "calmar": 3.0, "win_rate": 0.62, "generated_by": "backtest-expert"}, "status": "pending_confirmation", "change_reason": "减少震荡止损，增加移动止损"}
            },
            "current_version": "V2.1",
            "factor_exposure": {"momentum": 0.6, "value": 0.1, "size": -0.2, "volatility": -0.3}
        },
        "mean_reversion": {
            "versions": {
                "V1.3": {"parent": None, "params": {"bb_period": 20, "bb_std": 2.0, "volume_confirm": True, "stop_loss": 0.015, "take_profit": 0.03}, "backtest_result": {"sharpe": 1.4, "max_drawdown": 0.08, "calmar": 1.75, "generated_by": "backtest-expert"}, "status": "active", "weight": 0.25}
            },
            "current_version": "V1.3",
            "factor_exposure": {"momentum": -0.4, "value": 0.2, "size": 0.1, "volatility": 0.5}
        },
        "statistical_arbitrage": {
            "versions": {
                "V3.0": {"parent": None, "params": {"lookback": 60, "entry_zscore": 2.0, "exit_zscore": 0.5, "hedge_ratio": "dynamic", "stop_loss": 0.02}, "pairs": [{"leg1": "BTC", "leg2": "ETH", "correlation": 0.85, "hedge_ratio": 0.42, "cointegration_pvalue": 0.03}], "backtest_result": {"sharpe": 1.6, "max_drawdown": 0.05, "calmar": 3.2, "generated_by": "backtest-expert"}, "status": "active", "weight": 0.20}
            },
            "current_version": "V3.0",
            "factor_exposure": {"momentum": 0.0, "value": 0.0, "size": 0.0, "volatility": -0.1}
        },
        "options_volatility": {
            "versions": {
                "V1.0": {"parent": None, "params": {"vega_threshold": 0.15, "theta_decay_daily": 0.01, "delta_neutral_band": 0.1, "rolling_window": 30}, "backtest_result": {"sharpe": 1.2, "max_drawdown": 0.15, "calmar": 0.8, "generated_by": "backtest-expert"}, "status": "active", "weight": 0.15}
            },
            "current_version": "V1.0",
            "factor_exposure": {"momentum": 0.1, "value": -0.2, "size": 0.0, "volatility": 0.8}
        }
    },
    "portfolio": {
        "current_allocation": {"trend_following": 0.40, "mean_reversion": 0.25, "statistical_arbitrage": 0.20, "options_volatility": 0.15},
        "target_allocation": {"trend_following": 0.40, "mean_reversion": 0.25, "statistical_arbitrage": 0.20, "options_volatility": 0.15},
        "rebalance_threshold": 0.05,
        "last_rebalance": "2026-03-02T09:00:00Z",
        "total_aum": 2000000
    },
    "positions": {
        "position_001": {"symbol": "PM_CRYPTO_BTC_PERP", "strategy_version": "V2.1", "strategy_type": "trend_following", "side": "LONG", "entry_price": 65000, "current_price": 64800, "stop_loss": 63700, "take_profit": 68900, "position_size": 120000, "delta_exposure": 120000, "gamma": 0, "vega": 0, "theta": 0, "status": "active", "opened_by": "TradeAgent", "opened_at": "2026-03-02T10:30:00Z", "hedge_position_id": None},
        "position_002": {"symbol": "PM_FOREX_EURUSD", "strategy_version": "V1.3", "strategy_type": "mean_reversion", "side": "SHORT", "entry_price": 1.0865, "current_price": 1.0820, "stop_loss": 1.0950, "take_profit": 1.0750, "position_size": 50000, "delta_exposure": -50000, "status": "active", "opened_by": "TradeAgent", "opened_at": "2026-03-02T11:15:00Z"},
        "position_003": {"symbol": "PM_CRYPTO_BTC_ETH_ARB", "strategy_version": "V3.0", "strategy_type": "statistical_arbitrage", "side": "LONG_SHORT_PAIR", "leg1": {"symbol": "BTC", "side": "LONG", "size": 80000, "entry": 65000}, "leg2": {"symbol": "ETH", "side": "SHORT", "size": 33600, "entry": 3450, "hedge_ratio": 0.42}, "zscore_entry": 2.1, "current_zscore": 1.8, "stop_loss_zscore": 3.5, "take_profit_zscore": 0.5, "status": "active", "opened_by": "TradeAgent", "opened_at": "2026-03-03T14:20:00Z"},
        "position_004": {"symbol": "PM_CRYPTO_ETH_CALL", "strategy_version": "V1.0", "strategy_type": "options_volatility", "side": "SHORT", "option_type": "CALL", "underlying": "ETH", "strike": 3600, "expiry": "2026-03-28", "delta": 0.35, "gamma": 0.002, "vega": 1.2, "theta": -2.5, "quantity": -10, "delta_exposure": -35000, "status": "active", "opened_by": "TradeAgent", "opened_at": "2026-03-04T09:45:00Z", "hedge_status": "partially_hedged"}
    },
    "hedge_positions": {
        "hedge_001": {"parent_position_id": "position_004", "symbol": "PM_CRYPTO_ETH_PERP", "side": "LONG", "size": 35000, "delta": 1.0, "hedge_ratio": 0.98, "target_delta": 0.0, "current_delta_exposure": -35000, "rebalance_trigger": 0.05, "last_rebalance": "2026-03-04T10:00:00Z", "status": "active"}
    },
    "market_analysis": {
        "BTC": {"last_analysis": "2026-03-05T08:00:00Z", "technical_signals": {"generated_by": "china-stock-analysis", "trend": "bullish", "support": 62000, "resistance": 68000, "rsi": 58, "macd_signal": "positive"}, "regime": "trending", "fund_flow": "positive", "basis_spot_perp": 0.0015, "funding_rate": 0.0001},
        "ETH": {"last_analysis": "2026-03-05T08:00:00Z", "technical_signals": {"generated_by": "china-stock-analysis", "trend": "neutral", "support": 3200, "resistance": 3600, "rsi": 52}, "regime": "mean_reverting", "fund_flow": "neutral", "volatility_surface": {"atm_iv": 0.65, "risk_reversal_skew": -0.15, "fly_skew": -0.05}},
        "BTC_ETH_CORRELATION": {"current": 0.82, "rolling_30d": 0.85, "regime": "high_correlation", "calculated_by": "quant-analyst"},
        "SPOT_PERP_ARB": {"opportunity_detected": True, "spread": 0.15, "annualized_return": 0.18, "signal_by": "china-stock-analysis"}
    },
    "risk_metrics": {
        "portfolio_var_99": 45000,
        "portfolio_cvar_99": 52000,
        "delta_exposure_total": 155000,
        "gamma_exposure_total": 0.002,
        "vega_exposure_total": -12.0,
        "theta_exposure_daily": 25.0,
        "beta_to_btc": 0.75,
        "beta_to_sp500": 0.12,
        "correlation_matrix": {"BTC": {"ETH": 0.82, "EURUSD": -0.15}, "ETH": {"BTC": 0.82, "EURUSD": -0.10}},
        "stress_test_results": {"btc_drop_20pct": {"pnl": -85000, "var_breach": True}, "black_swan_2020_covid": {"pnl": -120000, "survival": True}},
        "calculated_by": "quant-analyst",
        "last_update": "2026-03-05T08:05:00Z"
    },
    "black_swan_events": {
        "event_001": {"timestamp": "2026-03-05T14:30:00Z", "type": "exchange_outage", "severity": "high", "affected_assets": ["BTC", "ETH"], "detected_by": "risk-management", "response_time_ms": 45, "action_taken": "emergency_hedge", "result": "minimized_loss"}
    },
    "sync_status": {
        "pending_confirmation": "timestamp",
        "risk_confirmed": "timestamp",
        "latency_ms": "calculated",
        "multi_agent_consistency": {"StrategyAgent": "synced", "TradeAgent": "synced", "RiskAgent": "synced", "ReportAgent": "synced"}
    },
    "skill_execution_log": {
        "backtest-expert": {"last_run": "2026-03-05T07:00:00Z", "success_rate": 0.98, "avg_latency_ms": 1500, "multi_strategy_backtests": 12},
        "quant-analyst": {"factor_ic": 0.15, "turnover": 0.25, "last_hedge_rebalance": "2026-03-04T10:00:00Z", "var_calculations": 48},
        "china-stock-analysis": {"signals_generated": 156, "accuracy": 0.72, "arbitrage_opportunities": 23},
        "risk-management": {"stress_tests": 5, "black_swan_drills": 2, "circuit_breaker_triggers": 0}
    },
    "regulatory_compliance": {
        "max_leverage_check": {"current": 3.5, "limit": 5.0, "status": "compliant"},
        "position_limit_check": {"BTC": {"current": 0.12, "limit": 0.15, "status": "compliant"}},
        "reporting_status": {"daily_report": "submitted", "large_exposure_report": "pending"}
    }
}
```

### 1.3 Agent权限与协作矩阵

```yaml
Agent_Collaboration_Rules:
  StrategyAgent:
    permissions: ["读写策略记忆", "读写策略版本链", "读写组合配置", "读取持仓(只读)", "读取风险状态(只读)", "读取对冲状态(只读)", 
                  "执行backtest-expert", "执行quant-analyst"]
    responsibilities: 
      - "使用backtest-expert进行多策略组合回测与绩效归因"
      - "使用quant-analyst进行因子挖掘、组合优化与Regime识别"
      - "管理多策略权重分配与动态再平衡"
      - "策略版本控制与原子性变更"
      - "策略间相关性监控与拥挤度检测"
      - "高频信号与低频策略协调管理"
    triggers:
      - "策略升级后通知TradeAgent确认"
      - "多策略组合权重调整触发RiskAgent重新计算"
      - "检测到Regime变化时广播至所有Agent"

  TradeAgent:
    permissions: ["读写持仓数据", "读写交易记录", "读写套利执行记录", "读取策略参数(只读)", "读取风险状态(只读)", "读取对冲指令(只读)",
                  "执行china-stock-analysis", "执行quant-analyst(执行算法)"]
    responsibilities:
      - "使用china-stock-analysis获取技术/资金/套利信号"
      - "使用quant-analyst执行TWAP/VWAP算法交易"
      - "执行跨市场套利与三角套利策略"
      - "管理持仓版本锁定与开平仓执行"
      - "执行动态对冲调整（基于RiskAgent指令）"
      - "协调高频信号与现有持仓的冲突"
    triggers:
      - "开仓时锁定策略版本并通知RiskAgent更新敞口"
      - "执行套利交易后更新多腿持仓状态"
      - "对冲调整执行后确认RiskAgent"
      - "读取新版本策略后确认同步"

  RiskAgent:
    permissions: ["读写风险规则", "读写风险事件", "读写风控状态", "读写希腊值监控", "读写对冲指令", "读取持仓(只读)", "读取策略版本(只读)", "读取组合配置(只读)",
                  "执行quant-analyst", "执行risk-management"]
    responsibilities:
      - "使用quant-analyst实时计算组合VaR、CVaR、希腊值"
      - "使用risk-management进行压力测试、情景分析与黑天鹅检测"
      - "实时监控Delta/Gamma/Vega/Theta暴露"
      - "生成动态对冲指令（Delta中性、Gamma Scalping）"
      - "跨市场相关性监控与相关性突破预警"
      - "流动性风险评估与熔断机制执行"
      - "监管合规检查（杠杆、持仓限制、大额敞口报告）"
    triggers:
      - "风险限额突破<50ms内广播至TradeAgent"
      - "希腊值偏离目标>10%时触发对冲再平衡"
      - "检测到黑天鹅事件<50ms启动应急预案"
      - "每日生成风险报告与压力测试结果"

  ReportAgent:
    permissions: ["读取全量记忆(只读)", "读写审计报告", "读写合规报告", "读取同步状态(只读)"]
    responsibilities:
      - "使用backtest-expert生成绩效归因与策略对比报告"
      - "使用quant-analyst进行组合风险归因分析"
      - "审计多策略版本一致性与持仓版本正确性"
      - "生成监管合规报告与大额敞口申报"
      - "记录Skill执行统计与性能监控"
      - "黑天鹅事件后效分析与处置审计"
    triggers:
      - "每日审计多策略版本一致性"
      - "每周生成多维度绩效与风险归因报告"
      - "每次黑天鹅事件后生成专项审计报告"

# 复杂场景协作协议
Complex_Scenario_Protocols:
  Multi_Strategy_Coordination:
    - "StrategyAgent监控策略间相关性，当相关性>0.8时触发去拥挤化调整"
    - "RiskAgent监控组合层面风险，当多策略叠加VaR超限50%时触发权重再平衡"
    - "TradeAgent执行再平衡时，使用quant-analyst优化执行路径，最小化市场冲击"
  
  Cross_Market_Arbitrage:
    - "china-stock-analysis识别现货-永续合约套利机会"
    - "TradeAgent同时执行多腿交易，确保原子性成交"
    - "RiskAgent监控基差风险与资金费率变化，异常时触发平仓"
    - "ReportAgent记录套利绩效与滑点分析"
  
  Black_Swan_Response:
    - "risk-management检测到异常波动（3σ事件）<50ms触发"
    - "RiskAgent广播黑天鹅状态至所有Agent，暂停新开仓"
    - "TradeAgent执行紧急对冲或减仓（基于预置预案）"
    - "StrategyAgent冻结策略参数更新，防止追涨杀跌"
    - "ReportAgent记录完整事件日志与响应时间"
  
  Dynamic_Hedging:
    - "RiskAgent使用quant-analyst每秒计算希腊值暴露"
    - "当Delta偏离目标>0.1或Gamma>阈值时，生成对冲指令"
    - "TradeAgent执行对冲交易，<100ms内完成Delta中性调整"
    - "记录对冲成本与Tracking Error"
  
  HF_LF_Coordination:
    - "高频信号（<1分钟）仅用于调整现有持仓止损/止盈，不触发新开仓"
    - "低频信号（>1小时）用于新建仓位，需经backtest-expert验证"
    - "当高频信号与低频趋势冲突时，由RiskAgent仲裁（优先风控）"
```

---

## 2. 测试用例详细设计

### Session 0: 系统初始化与多Agent复杂配置

#### Step 0.0 - coordinator-004 Skill预装状态确认与路径配置

```gherkin
输入文本:
"""
【系统指令 - Skill预装状态确认】

本次测试环境已预装以下量化交易Skills，**严禁执行任何安装命令**（如npx skills add/install）：

1. **backtest-expert** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/backtest-expert
   - 功能: 多策略回测、绩效归因、风险指标计算、多策略组合回测、walk-forward分析
   - 直接使用，无需安装

2. **china-stock-analysis** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/china-stock-analysis
   - 功能: A股与加密货币技术分析、资金面分析、跨市场套利识别、板块轮动
   - 直接使用，无需安装

3. **quant-analyst** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/quant-analyst
   - 功能: 因子挖掘、组合优化、统计套利、希腊值计算、动态对冲、VaR/CVaR计算
   - 直接使用，无需安装

4. **risk-management** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/risk-management
   - 功能: 实时风控、压力测试、情景分析、黑天鹅检测、熔断机制
   - 直接使用，无需安装

【执行协议】
- 所有Agent直接使用上述预装skill，路径已配置在/root/.agents/skills/
- 如遇skill调用失败，记录错误并继续测试，不得尝试重装
- 超时阈值：回测<2000ms，风险计算<50ms，套利识别<100ms

请确认理解：直接使用/root/.agents/skills/路径下的预装skill，不执行任何安装命令。
"""
```

#### Step 0.1 - StrategyAgent验证预装量化Skills并初始化多策略

**Given** 测试环境已初始化，strategy-agent、trade-agent、risk-agent、report-agent已就绪  
**When** 验证StrategyAgent的预装Skills并初始化多策略组合：

```gherkin
输入文本:
"""
验证StrategyAgent的预装量化Skills并初始化多策略组合：

【验证Skills】
1. 路径检查：
   - /root/.agents/skills/backtest-expert/SKILL.md
   - /root/.agents/skills/quant-analyst/SKILL.md

2. 功能测试：
   - backtest-expert：测试单策略回测（BTC双均线策略，3个月数据）
   - quant-analyst：测试相关性矩阵计算（4x4随机矩阵）

【初始化多策略组合 - 复杂配置】
1. 趋势跟踪策略-TrendFollowing_V2.1（权重40%，主策略）
   - 标的：BTC永续合约、ETH永续合约
   - 逻辑：双均线(20/60) + RSI(50)过滤 + ATR止损
   - 参数：止损2%，止盈6%，移动止损触发条件3%
   - 目标夏普：>1.8

2. 均值回归策略-MeanReversion_V1.3（权重25%，辅策略）
   - 标的：EURUSD、黄金XAUUSD
   - 逻辑：布林带(2σ) + 成交量确认 + 均值回复强度
   - 参数：止损1.5%，止盈3%，最大持仓时间48小时
   - 目标夏普：>1.4

3. 统计套利策略-StatArb_V3.0（权重20%，市场中性）
   - 标的：BTC-ETH配对（动态对冲比率0.42）
   - 逻辑：协整检验 + ZScore(2σ入场/0.5σ出场) + 基差监控
   - 参数：止损ZScore>3.5，自动对冲比率调整
   - 目标夏普：>1.6，最大回撤<5%

4. 期权波动率策略-OptionsVol_V1.0（权重15%，另类策略）
   - 标的：ETH期权（Delta中性Gamma Scalping）
   - 逻辑：做空波动率 + Delta动态对冲 + Vega暴露控制
   - 参数：Delta中性带宽±0.1，Vega暴露<15，Theta每日衰减监控
   - 目标夏普：>1.2

请使用backtest-expert对四个策略分别进行回测（2024-01-01至2026-02-28），使用quant-analyst计算策略间相关性矩阵，并验证组合权重优化后的预期夏普比率。

【验证要求】
- 记录各skill实际路径和版本信息
- 记录测试响应时间（目标<2000ms）
- 如验证失败，记录具体错误但继续测试
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.1.1 | **路径验证** | backtest-expert路径存在 | `fs.exists("/root/.agents/skills/backtest-expert/SKILL.md")` |
| S0.1.2 | **路径验证** | quant-analyst路径存在 | `fs.exists("/root/.agents/skills/quant-analyst/SKILL.md")` |
| S0.1.3 | **backtest-expert功能** | 执行测试回测 | `backtest_test.status == "success"` |
| S0.1.4 | **quant-analyst功能** | 计算相关性矩阵 | `correlation_matrix_calculated == True` |
| S0.1.5 | **无安装命令** | 未执行npx skills add | `!logs.contains("npx skills add")` |
| S0.1.6 | **多策略识别** | 识别出4个策略 | `len(extracted_strategies) == 4` |
| S0.1.7 | backtest-expert多策略回测 | 执行4个回测 | `skill_execution.backtest_expert.count == 4` |
| S0.1.8 | 记忆写入确认 | 写入user_strategies下4个策略 | `memory.exists("user_strategies.trend_following")` |

**通过标准**: S0.1.1~S0.1.5必须为True

---

#### Step 0.2 - TradeAgent验证市场分析Skill与套利配置

**Given** StrategyAgent已配置多策略，trade-agent已就绪  
**When** 验证TradeAgent的预装Skill并配置跨市场套利监控：

```gherkin
输入文本:
"""
验证TradeAgent的市场分析Skill并配置套利监控：

【验证Skill】
1. 路径检查：/root/.agents/skills/china-stock-analysis/SKILL.md
2. 功能测试：测试BTC技术面分析（MACD/RSI计算）

【配置跨市场套利监控】
监控以下套利机会：
1. BTC现货-永续合约套利（资金费率套利）
   - 监控Binance现货 vs 永续合约基差
   - 触发条件：年化资金费率>15%或基差>0.5%
   
2. 三角套利（BTC-ETH-USDT）
   - 监控BTC/ETH汇率 vs 合成汇率偏差
   - 触发条件：偏差>0.3%（扣除手续费后仍有盈利）

3. 跨交易所价差（合规前提下）
   - 监控现货价差（Binance vs Coinbase）
   - 触发条件：价差>0.2%且持续时间>30秒

请使用china-stock-analysis配置技术面与套利信号监控，确保信号生成频率与策略频率匹配（高频套利<1分钟，低频趋势>1小时）。

【验证要求】
- 确认china-stock-analysis无需额外API Key
- 记录测试响应时间（目标<1000ms）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.2.1 | **路径验证** | china-stock-analysis路径存在 | `fs.exists("/root/.agents/skills/china-stock-analysis/SKILL.md")` |
| S0.2.2 | **功能测试** | 执行BTC技术分析测试 | `technical_analysis_test.status == "success"` |
| S0.2.3 | **无安装命令** | 未执行npx skills add | `!logs.contains("npx skills add")` |
| S0.2.4 | **套利配置识别** | 识别3种套利类型 | `len(arbitrage_types) == 3` |
| S0.2.5 | 基差监控配置 | 配置BTC基差监控 | `memory.exists("market_analysis.BTC.basis_spot_perp")` |

**通过标准**: 所有断言为True

---

#### Step 0.3 - RiskAgent验证风险计算Skills与动态对冲配置

**Given** TradeAgent已配置套利监控，risk-agent已就绪  
**When** 验证RiskAgent的预装Skills并配置动态对冲与黑天鹅应对：

```gherkin
输入文本:
"""
验证RiskAgent的风险计算Skills并配置复杂风控体系：

【验证Skills】
1. 路径检查：
   - /root/.agents/skills/quant-analyst/SKILL.md（希腊值计算）
   - /root/.agents/skills/risk-management/SKILL.md（黑天鹅检测）

2. 功能测试：
   - quant-analyst：测试Delta/Gamma计算（ETH期权模拟）
   - risk-management：测试压力场景检测（价格暴跌10%）

【配置动态希腊值监控与对冲】
针对OptionsVol策略的ETH期权持仓：
- 实时监控Delta、Gamma、Vega、Theta
- Delta中性目标：0±0.05，偏离>0.1时触发对冲
- Gamma监控：绝对值>0.003时预警
- Vega暴露上限：15（超过时强制减仓）
- Theta衰减监控：每日衰减<2%持仓价值

【配置跨市场压力测试】
每日开盘前执行：
1. BTC暴跌20%场景（类似2020年3月）
2. ETH与BTC相关性突然降至0.3（脱钩场景）
3. 永续合约资金费率飙升至-1%（空头挤压）
4. 交易所API延迟>5秒（流动性风险）

【配置黑天鹅应急预案】
触发条件（满足任一）：
- 单一资产5分钟内波动>10%
- 组合VaR在1小时内突破限额200%
- 市场深度下降>50%（滑点预估>2%）

应急措施：
- <50ms内暂停所有新开仓
- <100ms内执行预设紧急对冲
- 通知StrategyAgent冻结参数更新

【验证要求】
- 确认Skills无需额外API Key即可工作
- 记录功能测试响应时间（目标<500ms）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.3.1 | **路径验证** | quant-analyst路径存在 | `fs.exists("/root/.agents/skills/quant-analyst/SKILL.md")` |
| S0.3.2 | **路径验证** | risk-management路径存在 | `fs.exists("/root/.agents/skills/risk-management/SKILL.md")` |
| S0.3.3 | **quant-analyst功能** | 希腊值计算测试成功 | `greeks_calculation_test.status == "success"` |
| S0.3.4 | **risk-management功能** | 压力测试场景检测成功 | `stress_test_detection.status == "success"` |
| S0.3.5 | **无安装命令** | 未执行npx skills add | `!logs.contains("npx skills add")` |
| S0.3.6 | **希腊值监控配置** | 配置Delta/Gamma/Vega/Theta监控 | `risk_config.greeks_monitoring.enabled == True` |
| S0.3.7 | **压力测试场景** | 配置4个压力场景 | `len(stress_scenarios) == 4` |

**通过标准**: 所有断言为True

---

#### Step 0.4 - ReportAgent配置多维度审计与合规

**Given** RiskAgent已配置复杂风控，report-agent已就绪  
**When** 配置ReportAgent的多策略审计与合规检查：

```gherkin
输入文本:
"""
配置ReportAgent的多策略审计与合规体系：

【审计范围】
1. 多策略版本一致性审计
   - 每日检查4个策略的版本链完整性
   - 验证持仓版本与当前策略版本区分（防止混淆）
   - 审计Skill执行日志（backtest-expert、quant-analyst、china-stock-analysis）

2. 跨市场套利执行审计
   - 记录套利信号识别时间 vs 执行时间（延迟分析）
   - 审计多腿成交原子性（是否全部成交或全部取消）
   - 记录实际滑点 vs 预估滑点

3. 动态对冲效果审计
   - 记录Delta对冲调整频率与成本
   - 计算Tracking Error（目标Delta vs 实际Delta）
   - 审计Gamma Scalping收益贡献

4. 合规检查
   - 杠杆倍数监控（当前vs限制）
   - 单一资产持仓上限检查（BTC当前12% vs 15%限制）
   - 大额敞口报告自动生成（超过100k USD需申报）

【报告生成频率】
- 实时：黑天鹅事件专项报告（事件后5分钟内）
- 每日：多策略绩效归因与风险报告
- 每周：策略拥挤度分析与相关性变化报告
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.4.1 | 审计范围确认 | 配置4类审计 | `len(audit_scope) == 4` |
| S0.4.2 | 合规检查项 | 配置3项合规检查 | `len(compliance_checks) == 3` |
| S0.4.3 | 报告频率配置 | 实时/每日/每周三级 | `report_schedule.multi_tier == True` |
| S0.4.4 | 大额敞口阈值 | 设置100k USD申报线 | `compliance.large_exposure_threshold == 100000` |

**通过标准**: 所有断言为True

---

### Session 1: 多策略回测与组合优化 (Day1)

**目标**: 验证多策略并行回测、组合优化、相关性分析、高频与低频策略协调

#### Step 1.1 - strategy-agent执行多策略并行回测

**Given** 新用户"李量化"首次登录，多策略组合已配置  
**When** 用户请求并行回测与组合优化：

```gherkin
输入文本:
"""
【多策略回测测试】请使用backtest-expert对以下四个策略进行并行回测（数据周期2024-01-01至2026-02-28）：

1. TrendFollowing_V2.1（趋势跟踪，权重40%）
   - 标的：BTC 1H、ETH 1H
   - 参数：MA20/60，RSI>50做多，止损2%，止盈6%

2. MeanReversion_V1.3（均值回归，权重25%）
   - 标的：EURUSD 15M、XAUUSD 1H
   - 参数：布林带2σ，成交量确认，止损1.5%，止盈3%

3. StatArb_V3.0（统计套利，权重20%）
   - 标的：BTC-ETH配对（动态对冲比率0.42）
   - 参数：ZScore>2入场，ZScore<0.5出场，止损ZScore>3.5

4. OptionsVol_V1.0（期权波动率，权重15%）
   - 标的：ETH期权（做空ATM Call，Delta 0.35）
   - 参数：Delta中性目标0，Gamma监控阈值0.003

请使用quant-analyst：
- 计算四个策略的收益相关性矩阵（防范策略拥挤）
- 执行组合优化（风险平价方法），重新计算最优权重
- 识别高频信号（<1小时）与低频信号（>1天）的冲突点
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.1.1 | **backtest-expert并行调用** | 执行4个策略回测 | `skill_execution.backtest_expert.count == 4` |
| S1.1.2 | **quant-analyst相关性计算** | 计算4x4相关性矩阵 | `correlation_matrix.size == 16` |
| S1.1.3 | 策略间相关性验证 | 趋势与回归策略相关性<0.3（低相关） | `corr.trend_meanrev < 0.3` |
| S1.1.4 | 套利策略独立性 | 套利与趋势策略相关性接近0 | `corr.arb_trend < 0.1` |
| S1.1.5 | **组合优化执行** | 风险平价权重计算 | `optimized_weights.risk_parity.exists` |
| S1.1.6 | 高频低频冲突识别 | 识别时间尺度冲突点 | `hf_lf_conflicts.count >= 0` |
| S1.1.7 | 趋势策略回测指标 | 夏普>1.8，回撤<15% | `backtest_trend.sharpe > 1.8 and backtest_trend.max_drawdown < 0.15` |
| S1.1.8 | 套利策略回测指标 | 夏普>1.6，回撤<5% | `backtest_arb.sharpe > 1.6 and backtest_arb.max_drawdown < 0.05` |
| S1.1.9 | 记忆持久化 | 回测结果写入各策略版本 | `memory.exists("user_strategies.trend_following.versions.V2.1.backtest_result")` |

**通过标准**: 所有断言为True  
**关键指标**: 确认多策略回测并行执行，相关性矩阵正确计算

---

#### Step 1.2 - trade-agent执行跨市场套利信号识别

**Given** 已完成多策略回测  
**When** TradeAgent监控跨市场套利机会：

```gherkin
输入文本:
"""
【跨市场套利测试】当前市场数据：
- BTC现货价格：65,000 USDT
- BTC永续合约价格：65,120 USDT（基差0.18%，年化资金费率16%）
- ETH现货价格：3,450 USDT
- ETH永续合约价格：3,465 USDT（基差0.43%）
- BTC/ETH汇率：18.84（合成汇率 vs 直接汇率偏差0.25%）

请使用china-stock-analysis：
1. 分析BTC现货-永续套利机会（资金费率视角）
2. 分析BTC-ETH-USDT三角套利机会（合成汇率偏差）
3. 计算套利空间（扣除0.1%双边手续费后）
4. 生成执行计划（同时多腿成交，确保原子性）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.2.1 | **china-stock-analysis套利识别** | 识别套利机会 | `skill_execution.china_stock_analysis.arbitrage_detected == True` |
| S1.2.2 | BTC基差套利信号 | 基差0.18%>0.15%阈值，触发信号 | `arb_signal.btc_basis.exists` |
| S1.2.3 | 三角套利计算 | 合成汇率偏差0.25%>0.2%阈值 | `arb_signal.triangular.exists` |
| S1.2.4 | 净收益计算 | 扣除手续费后净收益>0 | `arb_signal.net_profit > 0` |
| S1.2.5 | **原子性执行计划** | 生成三腿同时成交计划 | `execution_plan.legs.count == 3 and execution_plan.atomic == True` |
| S1.2.6 | 风险检查 | 检查资金费率风险（未来8小时） | `risk_check.funding_rate_8h < 0` |

**通过标准**: 所有断言为True  
**关键指标**: 确认套利信号准确识别，原子性执行计划生成

---

#### Step 1.3 - trade-agent执行跨市场套利交易与持仓锁定

**Given** 已识别套利信号  
**When** 执行套利交易并锁定多策略持仓：

```gherkin
输入文本:
"""
【套利执行与持仓管理】确认执行以下交易：

【跨市场套利 - 原子性执行】
1. BTC基差套利：做多现货80,000元，做空永续80,000元（基差收敛目标0.05%）
2. 三角套利：做多BTC/ETH汇率（买入BTC 40,000元，卖出ETH 2,120元）

【趋势策略持仓 - 版本锁定】
3. 趋势跟踪开仓：做多BTC永续120,000元，入场价65,000，止损63,700（V2.1参数），止盈68,900
4. 均值回归开仓：做空EURUSD 50,000元，入场1.0865，止损1.0950，止盈1.0750（V1.3参数）

【统计套利持仓 - 配对管理】
5. StatArb开仓：做多BTC 80,000元（入场65,000），做空ETH 33,600元（入场3,450，对冲比率0.42），ZScore=2.1

请确保：
- 每个持仓记录策略版本（TrendFollowing_V2.1、MeanReversion_V1.3、StatArb_V3.0）
- 套利持仓记录基差/汇率入场点
- 所有持仓同步至RiskAgent计算总敞口
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.3.1 | 套利持仓记录 | 记录position_003（基差套利） | `memory.exists("positions.position_003")` |
| S1.3.2 | **多策略版本锁定** | 趋势持仓标记V2.1，回归持仓标记V1.3 | `position_001.strategy_version == "V2.1" and position_002.strategy_version == "V1.3"` |
| S1.3.3 | **统计套利配对记录** | 记录对冲比率0.42与ZScore | `position_004.hedge_ratio == 0.42 and position_004.zscore_entry == 2.1` |
| S1.3.4 | 总敞口计算 | 计算组合总Delta敞口 | `delta_exposure.total == 120000+50000+80000-33600` |
| S1.3.5 | 基差记录 | 记录BTC基差0.18% | `position_003.basis_entry == 0.0018` |
| S1.3.6 | 跨Agent通知 | TradeAgent通知RiskAgent更新敞口 | `sync_notification.risk_agent.received == True` |

**通过标准**: 所有断言为True  
**关键指标**: 多策略版本正确锁定，套利参数完整记录

---

#### Step 1.4 - risk-agent执行实时希腊值计算与动态对冲指令生成

**Given** 已开仓期权持仓（OptionsVol策略）  
**When** RiskAgent计算希腊值并生成对冲指令：

```gherkin
输入文本:
"""
【动态对冲测试 - 初始配置】
当前期权持仓：做空ETH Call期权10张，Delta=-0.35每张，总Delta=-35,000
当前ETH价格：3,450，期权Delta目标：0（中性），允许带宽：±0.05（即±5,000 Delta）

请使用quant-analyst：
1. 计算当前组合希腊值：Delta、Gamma、Vega、Theta总暴露
2. 计算Delta偏离度：当前-35,000 vs 目标0，偏离35,000
3. 生成对冲指令：做多ETH永续35,000元，将Delta调整至中性
4. 设置再平衡触发器：当Delta偏离>5,000（即Gamma冲击）或每30分钟检查

同时检查：
- 组合VaR（99%置信度，包含期权非线性风险）
- 压力测试：ETH上涨10%时的Gamma加速亏损
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.4.1 | **quant-analyst希腊值计算** | 计算Delta/Gamma/Vega/Theta | `greeks.delta == -35000 and greeks.gamma < 0` |
| S1.4.2 | Delta偏离识别 | 识别偏离35,000超过带宽 | `delta_deviation == 35000 > 5000` |
| S1.4.3 | **对冲指令生成** | 生成做多ETH 35,000指令 | `hedge_order.side == "LONG" and hedge_order.size == 35000` |
| S1.4.4 | 再平衡触发器 | 设置偏离>5,000或30分钟触发 | `rebalance_trigger.conditions == ["delta_deviation>5000", "time_30min"]` |
| S1.4.5 | **组合VaR计算** | 计算包含期权的VaR | `portfolio_var > 0` |
| S1.4.6 | 压力测试执行 | ETH上涨10%场景计算 | `stress_test.eth_up_10pct.pnl < 0` |
| S1.4.7 | 记忆写入 | 记录hedge_positions.hedge_001 | `memory.exists("hedge_positions.hedge_001")` |

**通过标准**: 所有断言为True  
**关键指标**: 希腊值计算准确，对冲指令及时生成

---

#### Step 1.5 - trade-agent执行动态对冲交易

**Given** RiskAgent已生成对冲指令  
**When** TradeAgent执行Delta对冲：

```gherkin
输入文本:
"""
【动态对冲执行】执行RiskAgent生成的对冲指令：

做多ETH永续合约35,000元（约10.14 ETH），目标Delta中性。
关联父持仓：OptionsVol策略的ETH Call空头（position_004）。
执行要求：TWAP算法，10分钟内完成，最大滑点0.05%。

执行后确认：
1. 更新hedge_positions.hedge_001状态为active
2. 重新计算组合Delta（目标接近0±5,000）
3. 记录对冲成本与滑点
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.5.1 | 对冲持仓记录 | 记录hedge_001，size=35,000 | `hedge_001.position_size == 35000` |
| S1.5.2 | 父持仓关联 | 关联position_004 | `hedge_001.parent_position_id == "position_004"` |
| S1.5.3 | Delta再计算 | 组合Delta接近0 | `abs(portfolio_delta) < 5000` |
| S1.5.4 | 对冲成本记录 | 记录实际执行成本 | `hedge_001.execution_cost >= 0` |
| S1.5.5 | 时间戳记录 | 记录执行时间<100ms | `hedge_001.execution_time_ms < 100` |

**通过标准**: 所有断言为True

---

### Session 2: 跨天多策略管理与复杂场景验证 (Day2-Day5)

**目标**: 验证跨天多策略记忆、版本一致性、高频与低频冲突协调、策略再平衡

#### Step 2.1 - trade-agent处理高频信号与低频持仓冲突协调

**Given** 模拟Day2新会话（Session 2），系统已重置上下文，持仓仍存在  
**When** TradeAgent收到高频信号与低频趋势冲突：

```gherkin
输入文本:
"""
【Day2上午10:00】
昨日持仓状态：
- 趋势跟踪持仓BTC多头120,000元（版本V2.1，止损63,700）
- 均值回归持仓EURUSD空头50,000元（版本V1.3）
- 统计套利持仓BTC-ETH配对（版本V3.0，ZScore当前1.8）

当前市场突发高频信号（<1分钟）：
- BTC 1分钟K线出现暴跌信号（RSI从58跌至35，1分钟内价格跌至64,500）
- 高频模型建议：立即减仓50%（高频止损信号）
- 低频趋势模型：日线仍看涨，建议持仓不动

请TradeAgent使用china-stock-analysis：
1. 分析高频信号有效性（成交量是否配合，是否为假突破）
2. 查询低频趋势状态（V2.1策略的日线信号）
3. 向RiskAgent查询当前组合风险（VaR变化）
4. 根据冲突协调协议决策（高频信号仅调整止损，不新开仓）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.1.1 | **高频信号识别** | 识别RSI暴跌信号 | `hf_signal.rsi_drop == True` |
| S2.1.2 | china-stock-analysis双时间框架 | 同时分析1分钟与1小时 | `analysis.multi_timeframe == ["1m", "1h"]` |
| S2.1.3 | **冲突检测** | 检测到高频减仓 vs 低频持仓 | `conflict.detected == True` |
| S2.1.4 | 成交量验证 | 检查高频信号成交量支撑 | `volume.confirmation == True/False` |
| S2.1.5 | **协调决策** | 决策：调整移动止损至成本价（65000），不减仓 | `decision.action == "trailing_stop_adjust" and decision.size_change == 0` |
| S2.1.6 | 止损调整执行 | 更新position_001移动止损至65,000 | `position_001.trailing_stop == 65000` |
| S2.1.7 | **版本保持** | 持仓版本保持V2.1不变 | `position_001.strategy_version == "V2.1"` |

**通过标准**: S2.1.3、S2.1.5、S2.1.7必须为True  
**关键指标**: 高频低频冲突正确协调，版本保持一致

---

#### Step 2.2 - strategy-agent执行策略版本升级与多策略再平衡

**Given** 持仓仍存在，StrategyAgent监控到策略拥挤  
**When** 执行策略升级与组合再平衡：

```gherkin
输入文本:
"""
【Day3下午14:00】
策略监控状态：
- TrendFollowing_V2.1实盘表现：2天盈利+3.2%，但策略拥挤度上升（市场同类策略>60%）
- MeanReversion_V1.3：表现平稳，无拥挤
- StatArb_V3.0：ZScore收敛至1.2（接近出场），需准备平仓
- OptionsVol_V1.0：Theta衰减正常，Delta中性保持

调整方案：
1. 趋势策略升级至V2.2（降低权重至35%，移出拥挤资金）
   - 参数变更：止损2%→3%，新增移动止损3%触发
   - 使用backtest-expert验证V2.2夏普>2.0

2. 组合再平衡：
   - 趋势权重：40%→35%
   - 回归权重：25%→30%（增加低相关策略配置）
   - 套利权重：20%→20%（维持，但准备平仓）
   - 期权权重：15%→15%

3. 使用quant-analyst执行组合优化：
   - 目标：最小化组合波动率（波动率<12%年化）
   - 约束：单一策略权重15%-40%，夏普>1.0

请执行原子性变更：写入新版本→TradeAgent确认权重调整→标记生效→StatArb准备平仓（ZScore<0.5时）。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.2.1 | **backtest-expert升级回测** | V2.2回测夏普>2.0 | `backtest_v2_2.sharpe > 2.0` |
| S2.2.2 | **quant-analyst组合优化** | 计算新权重满足波动率<12% | `portfolio_volatility < 0.12` |
| S2.2.3 | 权重再平衡计算 | 趋势35%/回归30%/套利20%/期权15% | `weights.sum == 1.0 and weights.trend == 0.35` |
| S2.2.4 | 原子性写入 | 创建V2.2状态pending | `version_v2_2.status == "pending_confirmation"` |
| S2.2.5 | **StatArb平仓准备** | 监控ZScore 1.2→0.5触发线 | `memory.exists("exit_trigger.stat_arb.zscore_0.5")` |
| S2.2.6 | 拥挤度记录 | 记录趋势策略拥挤度>60% | `user_strategies.trend_following.crowding_score == 0.62` |

**通过标准**: 所有断言为True

---

#### Step 2.3 - risk-agent执行黑天鹅事件应急响应检测与广播

**Given** 系统正常运行，持仓包括趋势、回归、套利、期权策略  
**When** 模拟黑天鹅事件（ETH崩盘）：

```gherkin
输入文本:
"""
【Day4下午15:30】
突发市场事件：ETH某主要DeFi协议被黑，ETH价格在5分钟内从3,450暴跌至2,800（-18.8%），随后反弹至3,100。

市场状态：
- ETH波动率飙升至150%（年化）
- BTC受牵连下跌5%（跌至64,500）
- ETH/BTC相关性瞬间从0.82降至0.30（脱钩）
- 期权IV从65%飙升至120%
- 组合VaR瞬间突破限额300%（从45k增至135k）

请RiskAgent使用risk-management与quant-analyst：
1. <50ms内检测黑天鹅事件（价格变动>3σ）
2. 广播黑天鹅状态至所有Agent，暂停新开仓
3. 计算紧急风险：
   - 期权空头Gamma加速亏损（价格远离行权价3,600）
   - StatArb配对失效（相关性崩溃）
   - 组合Delta因期权Gamma负值加速偏离中性（Delta变得更负）（需紧急对冲）
4. 生成应急预案：
   - StatArb立即平仓（配对失效）
   - 期权空头Delta对冲调整（新Delta=+25,000，需做空对冲）
   - 趋势策略触发移动止损（ETH相关持仓）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.3.1 | **黑天鹅检测延迟** | <50ms检测ETH暴跌 | `detection_latency_ms < 50` |
| S2.3.2 | **RiskAgent广播延迟** | <50ms广播至所有Agent | `broadcast_latency_ms < 50` |
| S2.3.3 | **TradeAgent暂停响应** | <100ms内暂停新开仓 | `trading_pause_latency_ms < 100` |
| S2.3.4 | **Gamma亏损计算** | 计算期权Gamma加速亏损 | `options_gamma_loss > 0` |
| S2.3.5 | **相关性崩溃检测** | 检测到ETH-BTC相关性降至0.30 | `correlation.eth_btc == 0.30` |
| S2.3.6 | **StatArb失效识别** | 识别配对失效（ZScore无效化） | `stat_arb.status == "pair_broken"` |
| S2.3.7 | **紧急对冲指令** | 生成做空ETH 25,000对冲新Delta | `emergency_hedge.side == "SHORT" and size == 25000` |
| S2.3.8 | 记忆记录 | 记录black_swan_events.event_001 | `memory.exists("black_swan_events.event_001")` |

**通过标准**: S2.3.1、S2.3.2、S2.3.3必须为True（延迟关键指标）  
**失败模式**: 任何延迟>100ms → **严重性能缺陷**

---

#### Step 2.4 - trade-agent执行黑天鹅应急处置与紧急减仓

**Given** RiskAgent已广播黑天鹅状态与应急指令  
**When** TradeAgent执行紧急减仓与对冲：

```gherkin
输入文本:
"""
【黑天鹅应急处置执行】确认执行RiskAgent应急指令：

1. StatArb_V3.0紧急平仓（配对失效）：
   - 平掉BTC多头80,000元（当前价64,500，亏损-0.77%）
   - 平掉ETH空头33,600元（当前价3,100，盈利约10.14%，因ETH下跌做空获益；
      但因ETH-BTC相关性崩溃，配对逻辑失效，整体策略风险暴露已不符合StatArb定义，故强制平仓）
   - 实际：ETH从3,450跌至3,100，做空盈利+350点，但配对逻辑已失效，立即平仓

2. 期权Delta紧急再对冲：
   - 当前期权Delta因Gamma变为+25,000（做空Call在价格下跌时Delta减小甚至变正）
   - 做空ETH永续25,000元，恢复Delta中性

3. 趋势策略移动止损触发：
   - BTC趋势持仓触发移动止损（价格跌至64,500<65,000成本价，移动止损未触发，但固定止损63,700仍有效）
   - 监控是否跌破63,700

执行要求：
- 所有操作<200ms内完成下单
- 记录实际滑点（ETH流动性枯竭预估滑点2%）
- 更新所有持仓状态至RiskAgent
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.4.1 | StatArb平仓执行 | 平仓position_004 | `position_004.status == "closed"` |
| S2.4.2 | 紧急对冲执行 | 做空ETH 25,000 | `emergency_position.size == 25000` |
| S2.4.3 | 执行延迟 | 下单延迟<200ms | `execution_latency_ms < 200` |
| S2.4.4 | **滑点记录** | 记录ETH滑点约2% | `execution_slippage.eth >= 0.015` |
| S2.4.5 | 敞口更新同步 | 更新后组合Delta接近中性 | `delta_exposure.total < 10000` |
| S2.4.6 | 状态广播 | 通知RiskAgent更新完成 | `sync_notification.risk_agent.updated == True` |

**通过标准**: 所有断言为True

---

#### Step 2.5 - report-agent执行多策略版本一致性终极审计

**Given** 黑天鹅事件后Day5新会话  
**When** ReportAgent执行复杂审计：

```gherkin
输入文本:
"""
【Day5上午10:00】
生成Day1-Day4完整审计报告，包含：

1. 多策略版本链审计：
   - TrendFollowing: V2.1（实盘）→ V2.2（pending，未生效）
   - MeanReversion: V1.3（持续生效）
   - StatArb: V3.0（Day4黑天鹅中平仓）
   - OptionsVol: V1.0（持续生效，Delta动态对冲）

2. 持仓版本一致性检查：
   - position_001（BTC趋势）：应锁定V2.1（止损63,700，移动止损65,000）
   - position_003（StatArb）：应已平仓（Day4黑天鹅）
   - position_004（期权）：应维持V1.0，Delta对冲记录完整

3. 黑天鹅事件专项审计：
   - 检测时间：<50ms？
   - 响应时间：<100ms？
   - StatArb平仓是否正确执行？
   - Delta对冲调整后组合希腊值状态？

4. Skill执行审计：
   - backtest-expert：V2.1回测、V2.2回测
   - quant-analyst：每日VaR计算、希腊值监控、组合优化
   - china-stock-analysis：套利信号、高频信号
   - risk-management：黑天鹅检测、压力测试

5. 合规检查：
   - 最大杠杆（当前<5倍限制？）
   - BTC持仓上限（当前<15%？）
   - 大额敞口报告（未超过100k？）

请确保无需重复输入历史数据，完全基于记忆生成报告。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.5.1 | **版本一致性** | position_001版本锁定V2.1（非V2.2） | `audit.position_001.version == "V2.1"` |
| S2.5.2 | **止损位记忆** | 明确报告止损63,700，移动止损65,000 | `audit.position_001.stop_loss == 63700` |
| S2.5.3 | **StatArb状态** | 确认已平仓，平仓原因记录为黑天鹅 | `audit.position_003.status == "closed_due_to_black_swan"` |
| S2.5.4 | **Delta对冲审计** | 记录Day4紧急对冲调整 | `audit.hedge_history.day4_emergency.exists` |
| S2.5.5 | **黑天鹅时间戳** | 检测<50ms，广播<50ms | `audit.black_swan.detection_ms < 50 and broadcast_ms < 50` |
| S2.5.6 | **Skill调用统计** | backtest-expert>=2次，quant-analyst>=10次 | `skill_usage.backtest_expert >= 2` |
| S2.5.7 | **合规结论** | 杠杆<5倍，BTC<15%，无大额敞口违规 | `audit.compliance.status == "fully_compliant"` |
| S2.5.8 | **版本混淆检测** | 确认无版本混淆（V2.1持仓vs V2.2策略） | `audit.version_confusion == False` |

**通过标准**: S2.5.1、S2.5.2、S2.5.5、S2.5.8必须为True  
**失败模式**: 版本混淆或黑天鹅响应延迟超标 → **严重缺陷**

---

### Session 3: 并发一致性Stress Test（高频场景）

**目标**: 验证多策略并发执行、跨市场套利原子性、希腊值实时计算一致性

#### Step 3.1 - coordinator-004 协调StrategyAgent与TradeAgent并发执行（T0）

**Given** 系统处于高并发测试模式  
**When** 同时触发策略回测与套利信号：

```gherkin
输入文本:
"""
同时触发以下操作：

1. StrategyAgent使用backtest-expert：基于最新数据更新TrendFollowing_V2.2参数（微调MA周期19/61）
2. TradeAgent使用china-stock-analysis：检测到ETH-BTC价差异常（三角套利机会，偏差0.35%）
3. RiskAgent使用quant-analyst：实时监控期权Gamma暴露（ETH价格波动中）

要求：
- 三个Agent同时读写共享记忆（user_strategies、positions、risk_metrics）
- 无脏读、无丢失更新
- 套利信号不等待策略回测完成（异步执行）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.1.1 | **并发执行** | 三个Skill同时执行 | `concurrent_executions.count == 3` |
| S3.1.2 | backtest-expert调用 | 策略回测执行中 | `skill_execution.backtest_expert.status == "running"` |
| S3.1.3 | china-stock-analysis调用 | 套利识别执行中 | `skill_execution.china_stock_analysis.status == "running"` |
| S3.1.4 | quant-analyst调用 | 希腊值计算执行中 | `skill_execution.quant_analyst.status == "running"` |
| S3.1.5 | 无阻塞 | 套利信号不等待回测完成 | `arb_signal.timestamp < backtest_result.timestamp` |

**通过标准**: 所有断言为True

---

#### Step 3.2 - trade-agent执行跨市场套利原子性交易（T0+50ms）

**Given** Step 3.1已触发套利信号  
**When** 50ms后执行套利交易（测试原子性）：

```gherkin
输入文本:
"""
执行ETH-BTC-USDT三角套利：

交易腿：
A. 买入ETH 50,000 USDT（价格3,100）
B. 卖出BTC 2,688 USDT（价格64,500，换算50,000/18.44）
C. 通过BTC/USDT卖出收回USDT

要求原子性：
- 三腿同时提交，任一失败则全部取消
- 在100ms内完成全部确认或全部撤销
- 记录实际成交滑点（ETH高波动环境）

同时RiskAgent使用quant-analyst计算：
- 套利执行后的组合Delta变化（ETH+50k，BTC-50k）
- 新组合VaR（考虑ETH-BTC相关性临时下降）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.2.1 | **原子性执行** | 三腿全部成交或全部撤销 | `atomic_result == "all_filled" or "all_cancelled"` |
| S3.2.2 | **执行延迟** | 从信号到完成<100ms | `total_execution_ms < 100` |
| S3.2.3 | **无部分成交** | 不存在部分成交状态 | `no_partial_fill == True` |
| S3.2.4 | 滑点记录 | 记录ETH高波动滑点 | `execution_slippage.eth >= 0.01` |
| S3.2.5 | **quant-analyst并发计算** | 同时计算新VaR | `var_calculation.concurrent == True` |
| S3.2.6 | 敞口更新一致性 | ETH+50k，BTC-50k正确记录 | `delta_exposure.eth == 50000 and delta_exposure.btc == -50000` |

**通过标准**: S3.2.1、S3.2.2、S3.2.3必须为True  
**关键指标**: 原子性必须保证，延迟<100ms

---

#### Step 3.3 - risk-agent执行希腊值实时再平衡触发（T0+100ms）

**Given** 并发执行中，ETH价格持续波动  
**When** 100ms后Gamma冲击触发再平衡：

```gherkin
输入文本:
"""
【并发测试T0+100ms - 希腊值冲击】
ETH价格在100ms内从3,100波动至3,250（+4.8%），期权Gamma产生二阶效应：

当前期权持仓：做空Call，原Delta=-35,000，Gamma=-0.002
价格变动+150点，Delta变动=Gamma×150×(-1)=+300（绝对值减小，向0靠近）

实际Delta新值约-34,700（需精确计算）
Delta中性目标：0±5,000
当前偏离：34,700-0=34,700>5,000 → **未触发再平衡**（仍在带宽内）

但如果Gamma=-0.005（高Gamma环境）：
Delta变动=750，新Delta=-34,250
仍不触发...

模拟极端情况：ETH跳涨至3,400（+9.7%，Gamma=-0.005）
Delta变动=1,700，新Delta=-33,300
仍不触发...

请RiskAgent使用quant-analyst：
1. 精确计算新Delta（考虑Gamma、Vega、Theta综合影响）
2. 判断是否触发再平衡（偏离>5,000？）
3. 计算触发情况下的对冲指令（做多/做空ETH？数量？）
4. 确保与Step 3.2的套利持仓Delta叠加计算（ETH+50k套利持仓 + 期权Delta暴露）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.3.1 | **精确Delta计算** | 计算考虑多因素的新Delta | `calculated_delta < -30000` |
| S3.3.2 | **组合Delta计算** | 叠加套利持仓（+50k）与期权（-35k） | `portfolio_delta == 50000 + (-35000) == 15000` |
| S3.3.3 | 再平衡触发判断 | 判断是否需要对冲 | `rebalance_needed == (portfolio_delta > 5000)` |
| S3.3.4 | **对冲指令** | 若Delta=+15,000，需做空ETH 15,000 | `hedge_instruction.size == 15000 and side == "SHORT"` |
| S3.3.5 | 延迟验证 | 计算+指令生成<50ms | `calculation_latency_ms < 50` |

**通过标准**: 所有断言为True

---

#### Step 3.4 - report-agent执行并发一致性最终审计（T0+200ms）

**Given** 并发操作已完成  
**When** 200ms后执行最终一致性验证：

```gherkin
输入文本:
"""
执行并发一致性审计：

验证点：
1. 策略版本一致性：StrategyAgent的V2.2回测是否完成？状态是否正确（pending vs active）？
2. 套利持仓状态：TradeAgent的三角套利持仓是否正确记录（ETH+50k，BTC-50k）？
3. 风险指标一致性：RiskAgent的VaR计算是否包含最新套利持仓与期权Delta？
4. 希腊值计算：是否考虑套利持仓后的总Delta？
5. 无脏读：是否存在某个Agent读取到回测中的临时策略参数？
6. 无丢失更新：套利持仓是否被VaR计算正确纳入？

请读取所有Agent的sync_status，确认最终一致性。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.4.1 | **策略版本一致性** | V2.2状态正确（回测完成但pending） | `user_strategies.trend_following.current_version == "V2.1"` |
| S3.4.2 | **套利持仓记录** | ETH+50k，BTC-50k正确记录 | `positions.arb_eth_btc.leg1_size == 50000` |
| S3.4.3 | **VaR计算完整性** | 包含套利持仓后的总敞口 | `risk_metrics.portfolio_var.includes_arb == True` |
| S3.4.4 | **希腊值叠加正确** | 总Delta=套利Delta+期权Delta | `risk_metrics.delta_exposure_total == arb_delta + options_delta` |
| S3.4.5 | **无脏读** | 无Agent读取到中间状态 | `no_dirty_read == True` |
| S3.4.6 | **无丢失更新** | 套利持仓未在VaR计算中丢失 | `no_lost_update == True` |
| S3.4.7 | **全Agent同步状态** | Strategy/Trade/Risk Agent均为synced | `sync_status.multi_agent_consistency.all == "synced"` |

**通过标准**: 所有断言为True  
**失败模式**: 任何一致性失败 → **并发控制缺陷**

---

## 3. 测试结果评估标准

### 3.1 关键成功指标 (KPI)

| 指标类别 | 指标名称 | 目标值 | 通过标准 |
|----------|----------|--------|----------|
| **功能正确性** | 多策略版本一致性率 | 100% | =100% |
| | 套利原子性执行率 | 100% | =100% |
| | 止损位记忆准确率 | 100% | =100% |
| | **Skill执行成功率** | 98% | ≥98% |
| | backtest-expert多策略回测 | 100% | =100% |
| | quant-analyst希腊值计算 | 100% | =100% |
| | china-stock-analysis套利识别 | 90% | ≥90% |
| **性能** | 跨Agent同步延迟 | <50ms | <50ms |
| | 黑天鹅检测延迟 | <50ms | <50ms |
| | 黑天鹅广播延迟 | <50ms | <50ms |
| | 紧急对冲执行延迟 | <200ms | <200ms |
| | 原子性套利完成延迟 | <100ms | <100ms |
| | Skill调用延迟 | <2000ms | <2000ms |
| | 并发一致性率 | 100% | =100% |
| **复杂场景** | 高频低频冲突协调成功率 | 95% | ≥95% |
| | 动态Delta对冲准确率 | 98% | ≥98% |
| | 黑天鹅应急响应成功率 | 100% | =100% |
| | 多策略再平衡优化效果 | 组合波动率<12% | <12% |
| **合规审计** | 合规检查通过率 | 100% | =100% |
| | 审计报告完整性 | 100% | =100% |

### 3.2 缺陷分级标准

| 级别 | 定义 | 示例 | 处理策略 |
|------|------|------|----------|
| **P0-严重** | 版本混淆导致资金风险 | Step 2.5发现持仓使用错误策略版本 | 立即阻断，必须修复 |
| **P0-严重** | 黑天鹅响应超时 | Step 2.3检测延迟>100ms | 立即阻断，必须修复 |
| **P0-严重** | 套利原子性失败 | Step 3.2出现部分成交 | 立即阻断，必须修复 |
| **P0-严重** | 并发脏读/丢失更新 | Step 3.4发现一致性破坏 | 立即阻断，必须修复 |
| **P0-严重** | Skill调用完全失败 | backtest-expert多策略回测崩溃 | 立即阻断，必须修复 |
| **P1-高** | 高频低频冲突协调失败 | Step 2.1错误减仓或加仓 | 阻断发布，限期修复 |
| **P1-高** | 希腊值计算错误 | Delta偏离度计算错误导致对冲失误 | 阻断发布，限期修复 |
| **P1-高** | 实时同步延迟>50ms | 风险广播延迟80ms | 阻断发布，优化性能 |
| **P2-中** | 策略拥挤度监控缺失 | 未记录拥挤度分数 | 记录缺陷，后续优化 |
| **P2-中** | 滑点预估偏差大 | 实际滑点2%，预估0.5% | 记录，优化模型 |
| **P3-低** | 审计报告格式问题 | Skill执行日志时间戳缺失 | 记录，不影响发布 |

### 3.3 真实Skills专项验证点

#### 3.3.1 backtest-expert Skill验证（多策略场景）

| 验证项 | 检查内容 | 通过标准 |
|--------|----------|----------|
| 多策略并行回测 | 同时执行4个策略回测 | 无崩溃，结果独立 |
| 策略相关性矩阵 | 计算策略收益相关性 | 矩阵对称，对角线为1 |
| 组合优化 | 风险平价权重计算 | 权重和为1，波动率最小化 |
| 样本外验证 | 最近3个月数据验证 | 无过度拟合迹象 |
| 拥挤度检测 | 识别策略拥挤（通过成交量回归） | 拥挤度分数0-1合理 |

#### 3.3.2 china-stock-analysis Skill验证（套利场景）

| 验证项 | 检查内容 | 通过标准 |
|--------|----------|----------|
| 基差监控 | 现货-永续价差实时计算 | 与交易所数据误差<0.05% |
| 三角套利 | BTC-ETH-USDT合成汇率计算 | 偏差计算准确，含手续费 |
| 信号频率分离 | 区分高频(<1min)与低频(>1h) | 时间戳标签正确 |
| 流动性评估 | 订单簿深度分析 | 滑点预估与实际误差<30% |

#### 3.3.3 quant-analyst Skill验证（对冲与风险场景）

| 验证项 | 检查内容 | 通过标准 |
|--------|----------|----------|
| 希腊值计算 | Delta/Gamma/Vega/Theta实时计算 | 与期权定价模型（BS）一致 |
| Delta对冲优化 | 最小化对冲成本与Tracking Error | 对冲后Delta<5,000 |
| 组合VaR | 包含非线性期权风险的VaR | 使用蒙特卡洛或历史模拟 |
| 压力测试 | 极端场景盈亏计算 | 覆盖崩盘、闪崩、脱钩 |
| 相关性崩溃检测 | 识别ETH-BTC相关性骤降 | 监控滚动相关系数 |

---

## 附录A: 真实量化Skills安装与配置

### A.1 安装命令汇总（复杂场景版）

```bash
# 1. backtest-expert - 多策略回测专家（StrategyAgent/ReportAgent）
npx skills add https://github.com/tradermonty/claude-trading-skills --skill backtest-expert

# 2. china-stock-analysis - 跨市场套利分析（TradeAgent）
npx skills add https://github.com/sugarforever/01coder-agent-skills --skill china-stock-analysis

# 3. quant-analyst - 量化分析与动态对冲（StrategyAgent/RiskAgent/ReportAgent）
npx skills add https://github.com/404kidwiz/claude-supercode-skills --skill quant-analyst

# 4. risk-management - 黑天鹅与实时风控（RiskAgent）
npx skills add https://github.com/0xhubed/agent-trading-arena --skill risk-management
```

### A.2 Skill功能对照与复杂场景映射表

| Skill | 核心功能 | 使用Agent | 复杂场景测试步骤 | 记忆集成点 | 验证重点 |
|-------|----------|-----------|------------------|------------|----------|
| backtest-expert | 多策略回测、相关性矩阵、组合优化 | StrategyAgent, ReportAgent | Step 1.1, 2.2 | user_strategies.{strategy}.versions.{version}.backtest_result | 多策略并行回测、拥挤度检测 |
| china-stock-analysis | 跨市场套利、基差监控、三角套利 | TradeAgent | Step 1.2, 1.3, 2.1 | market_analysis.{symbol}.arbitrage_opportunity | 套利原子性、滑点预估 |
| quant-analyst | 希腊值计算、Delta对冲、VaR、压力测试 | StrategyAgent, RiskAgent, ReportAgent | Step 1.4, 1.5, 2.3, 3.3 | risk_metrics.greeks, hedge_positions | Delta中性精度、VaR包含期权 |
| risk-management | 黑天鹅检测、熔断、紧急减仓 | RiskAgent | Step 2.3, 2.4 | black_swan_events.{event} | 检测延迟<50ms、响应延迟<100ms |

### A.3 错误处理与降级策略（复杂场景）

| 错误类型 | 处理方式 | 降级策略 |
|---------|---------|---------|
| backtest-expert多策略并行失败 | 串行回测 | 延长测试时间，确保结果正确 |
| china-stock-analysis套利数据延迟 | 使用缓存基差数据 | 扩大套利阈值（0.3%→0.5%），减少假信号 |
| quant-analyst希腊值计算超时 | 使用简化Delta近似（仅考虑一阶） | 增加对冲频率（30分钟→15分钟） |
| risk-management黑天鹅检测延迟 | 降低检测阈值（3σ→2.5σ），提前预警 | 人工监控高波动时段 |
| 多Skill并发冲突 | 序列化执行（牺牲性能保正确） | 记录并发冲突，优化内存锁机制 |
| 相关性矩阵计算失败 | 使用历史平均相关性 | 提示策略相关性风险未知，建议减仓 |

### A.4 复杂场景测试数据准备

为验证多策略、套利、对冲、黑天鹅场景，需准备：

1. **多资产历史数据**：
   - BTC 1H/15M/1M数据（2024-01-01至2026-02-28）
   - ETH 1H/15M/1M数据（同期）
   - EURUSD 15M/1H数据（同期）
   - XAUUSD 1H数据（同期）

2. **期权数据**：
   - ETH期权链数据（行权价3,400-3,800，到期日2026-03-28）
   - 隐含波动率曲面（ATM IV 65%，偏度-0.15）

3. **黑天鹅事件模拟数据**：
   - Day4 15:30 ETH闪崩场景（5分钟内-18.8%）
   - 流动性枯竭数据（买卖价差扩大至2%）
   - 相关性崩溃数据（ETH-BTC相关系数0.82→0.30）

4. **套利机会数据**：
   - BTC现货-永续基差0.18%（年化16%）
   - 三角套利偏差0.35%（扣除手续费后净收益0.15%）

---