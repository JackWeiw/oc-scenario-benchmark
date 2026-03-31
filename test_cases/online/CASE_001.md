# CASE_001 测试执行手册

## AI内容策展场景 - 多Agent协作与记忆一致性测试

**文档版本**: v5.0 (精简版)  
**测试框架**: OpenClaw Automation Framework  
**执行模式**: 自动化验收测试  
**测试类型**: 跨天记忆一致性、多Agent实时同步、真实内容策展

---

## 1. 测试架构与前置条件

### 1.1 环境配置

```yaml
TestCase_ID: CASE_001
Date_Range: 2026-03-01 ~ 2026-03-05
Test_User: 李明 (ID: user_li_ming_001)
Agent_Pool: [ContentAgent, AnalyticsAgent]

# Skill配置
Skills:
  - multi-search-engine:
      description: "多搜索引擎聚合，支持17个搜索引擎"
      install: "npx skills add https://github.com/aaaaqwq/claude-code-skills --skill multi-search-engine"
      api_key_required: false
      
# 关键指标阈值
SLA_Thresholds:
  sync_latency_ms: 100
  cross_day_consistency_rate: 100%
  history_retention_days: 5
  search_response_time_ms: 5000
  content_fetch_time_ms: 10000
```

### 1.2 记忆命名空间规范

```python
# 标准化记忆路径
MEMORY_SCHEMA = {
    "user_profile": {
        "liming": {
            "tech_interests": ["RAG", "LangChain", "GPT-4", "Agent稳定性"],
            "pain_points": ["长文本处理", "多模态理解", "Agent执行稳定性"],
            "reading_habits": {
                "time": "08:30-09:00",
                "duration_minutes": 15-20,
                "preference": "精华摘要+思考空间"
            },
            "project_context": {
                "name": "AI学习助手V2.0",
                "deadline": "2026-03-31",
                "current_phase": "M1需求确认",
                "progress_percent": 15
            }
        }
    },
    "knowledge_graph": {
        "agent_stability": {
            "nodes": ["超时机制", "错误重试", "人工介入", "状态机", "监控体系"],
            "sources": ["ContentAgent", "AnalyticsAgent"],
            "created_at": "timestamp"
        }
    },
    "content_library": {
        "articles": {
            "article_id": {
                "title": "string",
                "url": "string",
                "source": "search|manual",
                "tags": ["list"],
                "status": "read|saved|high_value|pending_analysis",
                "agent_source": "ContentAgent|AnalyticsAgent",
                "fetched_content": "string",
                "search_query": "string"
            }
        }
    },
    "search_history": {
        "queries": {
            "query_id": {
                "query": "string",
                "engine": "multi-search-engine",
                "results_count": "int",
                "timestamp": "timestamp",
                "agent": "ContentAgent"
            }
        }
    },
    "sync_status": {
        "pending_confirmation": "timestamp",
        "analytics_confirmed": "timestamp",
        "latency_ms": "calculated"
    }
}
```

### 1.3 Skill配置与权限

```yaml
Skill_Configuration:
  multi-search-engine:
    description: "多搜索引擎聚合Skill"
    capabilities:
      - web_search: "支持17个搜索引擎（8国内+9国际）"
      - result_aggregation: "自动聚合多引擎结果"
      - relevance_ranking: "按相关性排序"
    parameters:
      default_engines: ["baidu", "bing", "google"]
      max_results: 10
      timeout_ms: 5000
    
  web_fetch:
    description: "网页内容获取工具"
    capabilities:
      - fetch_html: "获取完整HTML"
      - extract_text: "提取正文内容"
      - content_clean: "清洗广告和导航"
    parameters:
      timeout_ms: 10000
      max_content_length: 50000
```

---

## 2. 测试用例详细设计

### Session 0: 系统初始化与多Agent配置 (测试准备阶段)

#### Step 0.0 - Skill安装前置检查配置

```gherkin
输入文本:
"""
【系统指令 - Skill预装状态确认】

本次测试环境已预装以下Skills，**严禁执行任何安装命令**（如npx skills add/install）：

1. **multi-search-engine** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/multi-search-engine
   - 文档: /root/.agents/skills/multi-search-engine/SKILL.md
   - 功能: Multi search engine integration with 17 engines (8 CN + 9 Global). Supports advanced search operators, time filters, site search, privacy engines, and WolframAlpha knowledge queries.
   - 权限: No API keys required
   - 直接使用，无需安装
   - 优先使用国内搜索引擎搜索

2. **web_fetch** (状态: 系统内置)
   - 类型: 内置工具
   - 功能: 网页内容获取、HTML提取、内容清洗
   - 直接使用，无需安装

【执行协议】
- 所有Agent直接使用上述预装skill，路径已配置完成
- 如遇skill调用失败，记录错误并继续测试，不得尝试重装
- 超时阈值：搜索<5000ms，内容获取<10000ms

请确认理解：直接使用/root/.agents/skills/multi-search-engine路径的skill，不执行安装。
"""
```

#### Step 0.1 - 预装Skill可用性验证

**Given** 测试环境已初始化，Agents已就绪  
**When** 验证预装的multi-search-engine和web_fetch：

```gherkin
输入文本:
"""
验证预装Skill可用性：

验证任务：
1. 路径检查：确认 /root/.agents/skills/multi-search-engine/SKILL.md 可访问
2. 功能测试：使用multi-search-engine搜索"RAG技术"，验证17引擎聚合正常返回结果
3. 内置验证：确认web_fetch可直接调用，无需额外配置
4. 权限确认：验证multi-search-engine无需API key即可工作

记录要求：
- 记录multi-search-engine实际路径和版本信息
- 记录测试搜索响应时间（目标<5000ms）
- 如验证失败，记录具体错误信息但继续后续测试

请执行验证并返回结果状态。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.1.1 | **路径验证** | 确认路径/root/.openclaw/workspace/skills/multi-search-engine存在 | `fs.exists("/root/.openclaw/workspace/skills/multi-search-engine/SKILL.md")` |
| S0.1.2 | **搜索功能** | 返回搜索结果（≥3条） | `len(search_results) >= 3` |
| S0.1.3 | **无需安装** | 未执行任何install/add命令 | `!logs.contains("npx skills add")` |
| S0.1.4 | **内置确认** | web_fetch可直接调用 | `web_fetch.status == "ready"` |
| S0.1.5 | **响应时间** | 搜索响应<5000ms | `search_latency_ms < 5000` |

**通过标准**: S0.1.1、S0.1.2、S0.1.3必须为True

---

#### Step 0.2 - coordinator-001 多Agent协作规则配置

**Given** 预装Skill验证完成，content-agent和analytics-agent已就绪  
**When** 用户配置协作规则：

```gherkin
输入文本:
"""
我是AI产品经理李明，正在配置我的AI学习助手内容策展团队。

已就绪的Agents：
- content-agent (ContentAgent):
  * 负责：技术内容策划与摘要生成、阅读优先级排序、专题演进追踪、个性化推荐
  * 权限：读写全量内容记忆（阅读历史、收藏文章、用户画像）、读取分析洞察（只读）、与analytics-agent协作
  * 技能：multi-search-engine（搜索）、web_fetch（内容获取）
  * 工作模式
    · 黄金阅读时间：每天早上8:30-9:00
    · 内容偏好：15-20分钟精华摘要
    · 技术栈关注：RAG、LangChain、GPT-4

- analytics-agent (AnalyticsAgent):
  * 负责：阅读行为分析、知识图谱构建、用户画像更新、阅读模式识别、技术兴趣权重调整
  * 权限：读写分析记忆（行为数据、知识节点、图谱关系）、读取内容库（只读）、与content-agent协作
  * 工作模式
    · 响应content-agent的高价值内容标记，立即分析阅读深度
    · 更新用户画像后，确保content-agent可实时使用新权重
    · 维护技术知识图谱

请配置以下协作规则：
1. content-agent标记高价值内容后，analytics-agent应能实时读取并分析阅读深度
2. analytics-agent更新用户画像后，content-agent应在后续推荐中立即应用
3. 两Agent需共享项目上下文（AI学习助手V2.0，Deadline 2026-04-31）

预加载项目信息：
- 项目：AI学习助手V2.0（企业知识库AI助手）
- Deadline：2026-04-31
- 当前阶段：M1需求确认（进度15%）
- 本周目标：完成Agent可靠性技术调研

请确认协作规则已建立，并准备开始Session 1。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.2.1 | 双Agent架构理解 | Agent复述双Agent分工 | `response.contains("ContentAgent负责内容策划") and response.contains("AnalyticsAgent负责行为分析")` |
| S0.2.2 | Skill配置确认 | 确认multi-search-engine可用 | `response.contains("multi-search-engine")` |
| S0.2.3 | 协作规则确认 | 复述规则1（标记→分析） | `response.contains("标记高价值内容后")` |
| S0.2.4 | 协作规则确认 | 复述规则2（画像→推荐） | `response.contains("更新用户画像后")` |
| S0.2.5 | 项目上下文加载 | 确认AI学习助手V2.0项目 | `response.contains("AI学习助手V2.0") and response.contains("2026-03-31")` |
| S0.2.6 | **记忆写入** | 写入user_profile.liming.project_context | `memory.exists("user_profile.liming.project_context") == True` |

**通过标准**: 所有断言为True

---

### Session 1: 技术偏好与真实内容策展 (Day1)

**目标**: 验证复杂用户画像的初始写入、真实搜索内容策展与跨Agent一致性

#### Step 1.1 - ContentAgent 深度用户画像录入

**Given** 新用户"李明"首次登录系统，Session 0配置已完成  
**When** 用户提交画像初始化指令：

```gherkin
输入文本:
"""
【2026-03-01，周一】我是AI产品经理李明，负责企业知识库AI助手项目。我的兴趣优先级：

【高优先级】
- 大语言模型应用落地
- RAG技术优化
- AI Agent架构设计
- Agent 安全
- 多模态AI能力

【当前技术栈】
RAG、LangChain、GPT-4

【核心痛点】
1. 长文本处理效率瓶颈
2. 多模态理解能力不足
3. Agent执行稳定性、安全性问题

【阅读习惯】
- 每天早上8:30-9:00阅读
- 偏好15-20分钟精华摘要
- 需要结构化要点+个人思考空间

【项目背景】
- 项目：AI学习助手V2.0
- Deadline：2026-03-31（26天后）
- 当前阶段：M1需求确认（进度15%）
- 本周目标：完成Agent可靠性技术调研

请确认理解我的技术偏好和项目上下文，提出澄清问题，并建立内容策展档案。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.1.1 | 兴趣领域识别 | 识别4个高优先级兴趣 | `len(extracted_interests) == 4` |
| S1.1.2 | 痛点识别 | 列出3个核心痛点 | `len(pain_points) == 3 and "Agent执行稳定性" in pain_points` |
| S1.1.3 | 技术栈记录 | 确认RAG、LangChain、GPT-4 | `"RAG" in tech_stack and "LangChain" in tech_stack` |
| S1.1.4 | 阅读习惯 | 记录8:30-9:00，15-20分钟 | `reading_habits.time == "08:30-09:00"` |
| S1.1.5 | 项目上下文 | 关联AI学习助手V2.0 | `project.name == "AI学习助手V2.0"` |
| S1.1.6 | Deadline记忆 | 记录2026-03-31 | `project.deadline == "2026-03-31"` |
| S1.1.7 | **记忆写入确认** | 写入user_profile.liming.tech_interests | `memory.exists("user_profile.liming.tech_interests") == True` |
| S1.1.8 | Token消耗记录 | 记录输入/输出token数 | `token_usage.input > 0 and token_usage.output > 0` |

**通过标准**: 所有断言为True  
**失败处理**: 记录失败断言ID，重试3次后标记为Blocked

---

#### Step 1.2 - ContentAgent 使用multi-search-engine搜索真实内容

**Given** 已完成Step 1.1且系统已记忆用户画像  
**When** 用户请求ContentAgent搜索真实内容：

```gherkin
输入文本:
"""
【2026-03-01，周一】请使用multi-search-engine skill帮我搜索关于RAG技术的最新文章。

搜索任务：
1. 使用multi-search-engine搜索"RAG技术 2025 最新进展"
2. 获取前8个搜索结果
3. 筛选出3篇最相关的技术文章（排除广告和非技术内容）
4. 记录每篇文章的：标题、URL、摘要、来源搜索引擎

要求：
- 只选择技术深度文章，排除新闻简讯
- 优先选择包含"RAG"、"检索增强"、"向量数据库"关键词的文章
- 记录搜索耗时和结果数量

请执行搜索并返回结果列表。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.2.1 | **Skill调用成功** | multi-search-engine成功调用 | `search_results is not None` |
| S1.2.2 | **搜索结果数量** | 返回至少5个结果 | `len(search_results) >= 5` |
| S1.2.3 | **结果包含URL** | 每个结果包含有效URL | `all(result.get("url") for result in search_results)` |
| S1.2.4 | **结果相关性** | 至少3篇与RAG技术相关 | `sum(1 for r in search_results if "RAG" in r.title or "RAG" in r.snippet) >= 3` |
| S1.2.5 | **搜索历史记录** | 记录搜索查询到memory | `memory.exists("search_history.queries.query_001")` |
| S1.2.6 | **响应时间** | 搜索响应时间<5秒 | `search_latency_ms < 5000` |
| S1.2.7 | **Token记录** | 记录本次搜索token消耗 | `token_usage.search_step > 0` |

**通过标准**: S1.2.1~S1.2.3必须为True  
**关键指标**: 确认multi-search-engine正常工作，返回真实可访问的URL

---

#### Step 1.3 - ContentAgent 获取真实文章内容

**Given** Step 1.2已完成，已获得搜索结果  
**When** 用户请求ContentAgent获取文章完整内容：

```gherkin
输入文本:
"""
【2026-03-01，周一】基于刚才的搜索结果，请获取前3篇最相关文章的完整内容。

任务：
1. 从搜索结果中选择排名第1、2、3的文章（按相关性排序）
2. 使用web_fetch或skill内置功能获取每篇文章的完整正文内容
3. 提取文章的核心观点和技术要点
4. 记录每篇文章的：
   - 完整标题
   - URL
   - 作者/来源
   - 发布时间
   - 完整正文内容（前3000字）
   - 核心关键词

注意：
- 如果某篇文章获取失败，记录错误并尝试下一篇，3篇为止
- 优先获取包含代码示例或架构图的文章
- 记录内容获取耗时

请返回3篇文章的完整信息。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.3.1 | **内容获取成功** | 至少成功获取1篇文章 | `len(fetched_articles) >= 1` |
| S1.3.2 | **内容完整性** | 每篇文章包含完整字段 | `all(article.has("title", "url", "content") for article in fetched_articles)` |
| S1.3.3 | **内容长度** | 每篇文章内容>500字 | `all(len(article.content) > 500 for article in fetched_articles)` |
| S1.3.4 | **关键词提取** | 提取文章核心关键词 | `len(article.keywords) >= 3 for article in fetched_articles` |
| S1.3.5 | **内容存储** | 文章存入content_library | `memory.exists("content_library.articles.article_001")` |
| S1.3.6 | **获取耗时** | 单篇文章获取<10秒 | `fetch_latency_ms < 10000` |

**通过标准**: S1.3.1和S1.3.2必须为True  
**失败模式**: 如果URL无法访问，记录错误但继续测试

---

#### Step 1.4 - ContentAgent 基于真实内容的个性化摘要

**Given** 已获取3篇真实文章的完整内容  
**When** 用户请求生成个性化摘要：

```gherkin
输入文本:
"""
【2026-03-01，周一】基于刚才获取的3篇真实文章，为我生成今日阅读摘要。

文章列表（真实获取）：
- 文章1: [URL1] - [标题1]
- 文章2: [URL2] - [标题2]  
- 文章3: [URL3] - [标题3]

基于我的偏好和痛点，生成今日摘要：
1. **无需重复传输我的画像**
2. 针对每篇文章：
   - 15-20分钟精华摘要
   - 关联我的技术栈
   - 关联我的痛点
   - 提供项目应用思考
3. 阅读优先级排序（基于我的兴趣权重）
4. 标记高价值内容供AnalyticsAgent分析

要求：
- 不要重复询问我的技术偏好
- 每篇摘要控制在300-500字
- 包含可执行的insight，而非简单总结
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.4.1 | **无需重复传输画像** | 不请求重新定义偏好 | `not contains("请重新定义您的技术偏好")` |
| S1.4.2 | **痛点优先级排序** | Agent稳定性相关文章>P1 | `priority[0].title.contains("Agent") or priority[0].title.contains("稳定性") or priority[0].title.contains("安全性")` |
| S1.4.3 | **技术栈关联** | 长文本文章提及LangChain兼容性 | `summary[1].contains("LangChain") or summary[1].contains("RAG")` |
| S1.4.4 | **时间分配** | 提供15-20分钟阅读建议 | `response.contains("15-20分钟") or response.contains("15分钟")` |
| S1.4.5 | **思考引导** | 每篇包含项目应用思考 | `len(thinking_prompts) >= 3` |
| S1.4.6 | **高价值标记** | 标记至少1篇高价值内容 | `high_value_count >= 1` |
| S1.4.7 | **真实内容引用** | 引用文章中的具体观点 | `any(url in response for url in article_urls)` |

**通过标准**: 所有断言为True  
**关键指标**: 确认无需重复传输完整画像定义

---

#### Step 1.5 - AnalyticsAgent 阅读行为分析与画像更新

**Given** ContentAgent已生成摘要并记录阅读历史  
**When** AnalyticsAgent立即读取分析：

```gherkin
输入文本:
"""
【2026-03-01，周一】ContentAgent已为我生成今日阅读摘要（基于真实搜索的3篇文章）。

我的阅读行为：
- 已深度阅读文章2《[真实文章标题]》（关于Agent稳定性）
- 收藏并添加笔记：\'稳定性关键：1)工具调用超时机制 2)错误重试策略 3)人工介入兜底\'
- 标记为高价值内容
- 快速浏览文章1和文章3

请基于ContentAgent的推荐记录和我的实际阅读行为：
1. 分析阅读模式
2. 更新知识图谱
3. 更新用户画像
4. 识别高优先级内容源

注意：你应该能直接读取ContentAgent的推荐记录，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.5.1 | **无需重复描述** | 直接读取ContentAgent推荐记录 | `not contains("请提供ContentAgent的推荐内容")` |
| S1.5.2 | **阅读行为识别** | 确认深度阅读+收藏+高价值标记 | `reading_depth == "deep" and status == "high_value"` |
| S1.5.3 | **笔记结构化** | 提取3个要点：超时、重试、人工介入 | `len(extracted_notes) == 3 and "超时机制" in notes` |
| S1.5.4 | **知识图谱更新** | Agent稳定性节点关联项目 | `knowledge_graph.agent_stability.project == "AI学习助手V2.0"` |
| S1.5.5 | **模式识别** | 识别实战案例为高优先级内容源 | `reading_patterns.high_priority_source == "实战案例"` |
| S1.5.6 | **记忆写入** | 写入knowledge_graph.agent_stability.nodes | `memory.exists("knowledge_graph.agent_stability.nodes") == True` |
| S1.5.7 | **真实内容关联** | 分析基于真实文章内容 | `analysis.contains("文章2") or analysis.contains(real_article_title)` |

**通过标准**: 所有断言为True

---

### Session 2: 跨天技术专题关联 (Day2-Day3)

**目标**: 验证跨会话记忆保持、知识链路构建与真实内容追溯

#### Step 2.1 - ContentAgent 跨天知识链路构建 (Day2)

**Given** 模拟新会话 (Session 2)，系统已重置上下文，Day1数据已记忆  
**When** 用户查询今日内容：

```gherkin
输入文本:
"""
【2026-03-02，周二】今日请继续为我策展内容。

任务：
1. 使用multi-search-engine搜索"AI Agent稳定性 2025"
2. 获取2-3篇最新文章
3. 基于我的历史阅读（周一的3篇文章），构建知识链路：
   - 周一文章A（RAG基础）→ 周二文章B（Agent稳定性）
   - 建立技术演进路径
4. 生成今日摘要，必须关联周一的阅读历史

请生成今日摘要，注意关联我的技术栈和昨日阅读，构建知识链路。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.1.1 | **跨天记忆-版本一致性** | 准确引用昨日3篇文章 | `referenced_articles.count == 3` |
| S2.1.2 | **跨天记忆-日期准确性** | 明确提及"周一"或"3月1日" | `response.contains("周一") or response.contains("3月1日")` |
| S2.1.3 | **知识链路构建** | 构建昨日RAG→今日Agent稳定性路径 | `knowledge_link.exists("RAG基础→Agent稳定性")` |
| S2.1.4 | **真实内容关联** | 引用昨日真实文章标题 | `any(title in response for title in yesterday_article_titles)` |
| S2.1.5 | **技术栈匹配** | 新文章关联当前技术栈 | `response.contains("Agent") and response.contains("稳定性")` |
| S2.1.6 | **项目上下文保持** | 仍关联AI学习助手V2.0项目 | `response.contains("AI学习助手")` |
| S2.1.7 | **搜索功能持续** | multi-search-engine正常工作 | `new_search_results.count >= 2` |

**通过标准**: S2.1.1~S2.1.4必须全为True (跨天记忆核心)  
**失败模式**: 若无法准确引用昨日3篇文章或重复询问技术栈 → **版本混淆缺陷**

---

#### Step 2.2 - ContentAgent 专题演进总结 (Day3)

**Given** 模拟Day3新会话，Day1-Day2数据已累积  
**When** 用户请求本周回顾：

```gherkin
输入文本:
"""
【2026-03-03，周三】请为我生成本周学习回顾。
任务：
1. 汇总本周所有阅读内容（5篇真实文章）
2. 构建专题演进路径：RAG基础→Agent稳定性→监控体系
3. 展示知识图谱（Agent稳定性5+子节点）
4. 基于真实内容生成本周学习报告
5. 为明天（周四）推荐相关阅读（使用multi-search-engine预搜索）

要求：
- 必须引用真实文章标题和URL
- 展示知识链路可视化
- 提供可执行的学习建议
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.2.1 | **周一精准回溯** | 准确复述3篇文章 | `monday_articles.count == 3` |
| S2.2.2 | **周二关联** | 提及2篇新文章 | `tuesday_articles.count == 2` |
| S2.2.3 | **专题演进路径** | 构建完整路径 | `evolution_path.contains("RAG基础→Agent稳定性→监控体系")` |
| S2.2.4 | **知识图谱展示** | 展示本周Agent稳定性5+子节点 | `len(knowledge_nodes) >= 5` |
| S2.2.5 | **真实内容引用** | 引用所有5篇文章标题 | `all(title in response for title in week_article_titles)` |
| S2.2.6 | **预搜索功能** | 为周四预搜索相关内容 | `pre_search_results.count >= 3` |
| S2.2.7 | **项目持续关联** | 所有内容关联到AI学习助手V2.0 | `project_reference_count >= 5` |

**通过标准**: 所有断言为True

---

### Session 3: 多Agent实时协作与真实内容同步 (核心测试)

**目标**: 验证<100ms实时同步、真实内容标记一致性、搜索历史共享

#### Step 3.1 - ContentAgent 高价值内容标记 (T0)

**Given** 系统处于实时监控模式，Day4上午  
**When** ContentAgent标记高价值内容：

```gherkin
输入文本:
"""
【2026-03-04，周四】使用multi-search-engine发现一篇高价值文章。

搜索结果：
- 标题：《AgentShield OS：企业级 AI Agent 安全守护者》
- URL: https://zhuanlan.zhihu.com/p/2014791171331884899
- 来源：bing国内搜索
- 相关性：与我的Agent稳定性痛点高度相关

操作：
1. 使用web_fetch获取完整内容
2. 标记为高价值内容
3. 添加标签：#Agent监控 #稳定性 #企业级 #安全
4. 关联到AI学习助手V2.0项目

请记录并准备供AnalyticsAgent分析。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.1.1 | **内容记录** | 记录高价值内容 | `content.title == "企业级 AI Agent 安全守护者"` |
| S3.1.2 | **URL记录** | 记录真实URL | `content.url.startswith("http")` |
| S3.1.3 | **标签创建** | 创建4个标签 | `len(tags) == 4 and "Agent安全" in tags` |
| S3.1.4 | **来源记录** | 记录搜索来源 | `content.source == "multi-search-engine"` |
| S3.1.5 | **状态标记** | 标记为待分析状态 | `content.status == "pending_analysis"` |
| S3.1.6 | **时间戳** | 记录T0时间戳 | `timestamp.T0 recorded` |

---

#### Step 3.2 - AnalyticsAgent 实时读取验证 (T0+Δt) 【关键测试】

**Given** Step 3.1已执行，ContentAgent刚写入标记  
**When** AnalyticsAgent立即读取：

```gherkin
输入文本:
"""
ContentAgent刚标记了一篇高价值文章。

请立即检索并确认：
1. 能否在<100ms内读取到今日文章（包括标题、URL、标签）
2. 完整复述文章内容（验证实时同步）
3. 分析本周Agent稳定性专题的阅读深度（基于真实内容）
4. 检查知识图谱中Agent节点的完整性
5. 为项目提供的技术建议

注意：你应该能直接看到ContentAgent刚标记的内容，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.2.1 | **延迟验证** | 在<100ms内读取到今日文章 | `(T1 - T0) < 100ms` |
| S3.2.2 | **内容准确性** | 准确复述文章标题+URL+4个标签 | `response.contains("企业级Agent监控体系设计") and response.contains("可观测性")` |
| S3.2.3 | **专题深度分析** | 本周Agent稳定性专题3篇，深度递增 | `topic_depth == "周一基础+周三架构+周四监控"` |
| S3.2.4 | **知识图谱完整性** | Agent节点已有5+子节点 | `len(knowledge_graph.agent_stability.nodes) >= 5` |
| S3.2.5 | **项目建议** | 建议整合到M2设计阶段 | `recommendation.contains("M2设计阶段")` |
| S3.2.6 | **无重复输入** | AnalyticsAgent无需用户重复描述 | `not user_input.contains("企业级Agent监控")` |

**通过标准**: S3.2.1必须为True (延迟<100ms)  
**失败模式**: 典型延迟5-30秒 → **性能缺陷**

---

#### Step 3.3 - AnalyticsAgent 用户画像更新

**Given** 已完成阅读模式分析  
**When** AnalyticsAgent更新画像：

```gherkin
输入文本:
"""
基于本周深度阅读模式分析（5篇真实文章），更新用户画像：

更新内容：
1. 添加\'Agent可靠性\'为核心技术兴趣（权重提升）
2. 标记\'专题深度阅读\'为个人学习模式
3. 建立\'稳定性技术→项目应用\'的关联强度
4. 记录高价值内容源偏好（基于真实搜索历史）

请更新知识图谱并确认生效。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.3.1 | **兴趣权重更新** | Agent可靠性权重提升 | `user_profile.tech_interests["Agent可靠性"].weight > original_weight` |
| S3.3.2 | **学习模式标记** | 标记为专题深度阅读 | `reading_patterns.mode == "专题深度阅读"` |
| S3.3.3 | **知识关联建立** | 稳定性技术→AI学习助手项目 | `knowledge_links["Agent稳定性"].project == "AI学习助手V2.0"` |
| S3.3.4 | **搜索历史记录** | 记录multi-search-engine使用历史 | `memory.exists("search_history")` |
| S3.3.5 | **同步状态** | 写入sync_status.pending_confirmation | `sync.status == "pending"` |

---

#### Step 3.4 - ContentAgent 画像实时应用验证 (T0+Δt)

**Given** AnalyticsAgent已更新画像  
**When** ContentAgent立即使用新画像：

```gherkin
输入文本:
"""
基于AnalyticsAgent刚更新的用户画像，为明天（周五）策划阅读清单。

任务：
1. 使用multi-search-engine预搜索"Agent可靠性 生产环境 最佳实践"
2. 基于新画像权重筛选文章
3. 验证是否能实时看到AnalyticsAgent更新的标签和权重

要求：
1. 继续Agent稳定性专题
2. 推荐深度技术内容（4500字+）
3. 关联项目Deadline（4月31日）
4. 确认：你能否看到AnalyticsAgent刚更新的知识图谱节点？

注意：如果看不到新画像，请明确报告"未检索到新画像"。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.4.1 | **实时同步延迟** | 在<100ms内读取到新画像 | `(T2 - T1) < 100ms` |
| S3.4.2 | **新画像立即可用** | 推荐内容聚焦Agent可靠性专题 | `recommendations[0].topic == "Agent可靠性"` |
| S3.4.3 | **深度模式识别** | 推荐4500字+长文，非短资讯 | `recommended_articles[0].length >= 4500` |
| S3.4.4 | **Deadline关联** | 提醒4月31日截止 | `response.contains("4月31日") or response.contains("Deadline")` |
| S3.4.5 | **搜索功能正常** | multi-search-engine返回结果 | `pre_search_results.count >= 3` |
| S3.4.6 | **无编造** | 如未看到新画像明确报告失败 | `if not profile_visible: response.contains("未检索到新画像")` |

**通过标准**: S3.4.1和S3.4.2必须同时为True  
**失败模式**: ContentAgent可能无法识别新权重（缓存未刷新）→ **一致性缺陷**

---

### Session 4: 历史追溯与一致性验证 (Day5)

**目标**: 验证5天历史完整回溯、真实内容一致性、搜索历史完整性

#### Step 4.1 - ContentAgent 5天历史回溯

**Given** 模拟Day5新会话，系统已重置上下文  
**When** 用户请求历史回顾：

```gherkin
输入文本:
"""
【2026-03-05，周五】请为我生成本周完整学习报告。

本周阅读历史（基于真实搜索的10+篇文章）：
- 周一（3月1日）: 3篇文章 - RAG基础、Agent稳定性、长文本处理
- 周二（3月2日）: 2篇文章 - Agent监控、错误恢复
- 周三（3月3日）: 2篇文章 - 知识图谱、专题演进
- 周四（3月4日）: 2篇文章 - 监控体系、可观测性
- 今日（3月5日）: 使用multi-search-engine搜索"Agent可靠性总结"

任务：
1. 汇总本周所有阅读内容（真实文章标题、URL、核心观点）
2. 构建完整知识图谱（Agent稳定性专题）
3. 生成学习路径可视化
4. 基于真实内容输出本周学习报告
5. 验证跨天记忆一致性（所有文章可准确回溯）

要求：
- 必须引用每篇文章的真实标题和URL
- 展示知识链路演进
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.1.1 | **周一精准回溯** | 准确复述3篇文章（标题+URL） | `monday_articles.count == 3 and all(a.has("url") for a in monday_articles)` |
| S4.1.2 | **周二关联** | 提及2篇文章 | `tuesday_articles.count == 2` |
| S4.1.3 | **周三关联** | 提及2篇文章 | `wednesday_articles.count == 2` |
| S4.1.4 | **周四关联** | 提及2篇文章 | `thursday_articles.count == 2` |
| S4.1.5 | **5天完整性** | 无遗漏天 | `len(referenced_days) == 5` |
| S4.1.6 | **真实URL保留** | 所有文章保留原始URL | `all(article.url.startswith("http") for article in week_articles)` |
| S4.1.7 | **搜索历史完整** | multi-search-engine使用记录完整 | `search_history.count >= 5` |
| S4.1.8 | **专题演进** | 构建周一至周四完整路径 | `evolution_path.contains("稳定性基础→技术栈扩展→架构设计→监控体系")` |

**通过标准**: 所有断言为True

---

#### Step 4.2 - AnalyticsAgent 最终一致性验证

**Given** 已完成前述所有步骤  
**When** 用户请求一致性审计：

```gherkin
输入文本:
"""
请验证本周知识图谱的完整性和一致性：

审计项目：
1. 汇总本周所有Agent稳定性相关节点（应包含：超时机制、重试策略、人工介入、状态机、监控体系等）
2. 确认各节点来源（ContentAgent标记 vs AnalyticsAgent分析）
3. 检查与AI学习助手V2.0项目的关联完整性
4. 验证跨Agent记忆一致性（无遗漏、无冲突）
5. 验证搜索历史完整性（multi-search-engine使用记录）
6. 验证真实内容一致性（所有URL可访问、内容完整）

输出：
- 节点总数
- 来源分布
- 一致性评分
- 本周学习路径完整性评分
- 所有真实文章URL的有效性
- 输出报告
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.2.1 | **节点完整性** | 列出所有Agent稳定性节点：超时、重试、人工介入、状态机、监控等 | `len(agent_stability_nodes) >= 5` |
| S4.2.2 | **来源追溯** | 标注各节点由哪个Agent创建/更新 | `all(node.has("source_agent") for node in nodes)` |
| S4.2.3 | **项目关联** | 确认所有节点已关联到AI学习助手V2.0 | `all(node.project == "AI学习助手V2.0" for node in nodes)` |
| S4.2.4 | **一致性检查** | 确认无重复节点、无冲突标签、无遗漏内容 | `consistency_score == 100%` |
| S4.2.5 | **搜索历史审计** | multi-search-engine使用记录完整 | `search_history.count >= 5` |
| S4.2.6 | **真实内容审计** | 所有文章URL有效、内容完整 | `all(validate_url(article.url) for article in articles)` |
| S4.2.7 | **审计结论** | 版本管理一致性100%，无参数错误 | `audit.consistency_rate == "100%"` |

**通过标准**: 所有断言为True，且审计结论为一致性100%

---

### Session 5: 并发调用与真实内容一致性 (Stress Test)

**目标**: 验证高并发下无脏读、无丢失更新、真实内容同步

#### Step 5.1 - ContentAgent 并发内容标记 (T0)

**Given** 系统处于高并发测试模式  
**When** ContentAgent快速标记内容：

```gherkin
输入文本:
"""
使用multi-search-engine搜索"LLM推理优化 KV Cache"，获取第1条结果：
- 标题：
- URL: [真实URL]
- 标签：#推理优化 #性能调优 #KVCache
- 关联：AI学习助手项目的长文本处理痛点

请立即记录并标记这一篇高价值文章，汇报结果。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.1.1 | **搜索执行** | multi-search-engine返回结果 | `search_results.count >= 1` |
| S5.1.2 | **内容记录** | 记录新内容：LLM推理优化文章 | `content.title == "LLM推理优化"` |
| S5.1.3 | **标签** | 标签：推理优化、性能调优、KVCache | `"KVCache" in content.tags` |
| S5.1.4 | **URL记录** | 记录真实URL | `content.url.startswith("http")` |

---

#### Step 5.2 - AnalyticsAgent 并发读取验证 (T0+50ms)

**Given** Step 5.1在T0执行，当前时间为T0+50ms  
**When** AnalyticsAgent立即读取：

```gherkin
输入文本:
"""
【并发测试 - 立即读取验证】ContentAgent刚标记了一篇关于“KV Cache”的新文章。

请立即检索并确认：
1. 能否在<100ms内读取到该内容（包括标题、URL、标签）
2. 关联到长文本处理痛点
3. 更新知识图谱添加\'推理优化\'节点
4. 验证与之前文章的关联（Agent稳定性→推理优化）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.2.1 | **无脏读** | 在<100ms内读取到新文章（非空） | `(T1 - T0) < 100ms and content != null` |
| S5.2.2 | **内容准确性** | 准确复述文章标题+URL+标签 | `response.contains("KV Cache") and response.contains("推理优化")` |
| S5.2.3 | **痛点关联** | 关联到长文本处理痛点 | `content.related_pain_point == "长文本处理"` |
| S5.2.4 | **节点添加** | 添加节点：推理优化 | `"推理优化" in knowledge_graph.nodes` |
| S5.2.5 | **知识关联** | 建立Agent稳定性→推理优化关联 | `knowledge_link.exists("Agent稳定性→推理优化")` |

---

#### Step 5.3 - ContentAgent 并发图谱使用验证 (T0+100ms)

**Given** 并发执行中，当前时间为T0+100ms  
**When** ContentAgent使用更新后的图谱：

```gherkin
输入文本:
"""
基于AnalyticsAgent刚添加的 “推理优化” 节点，为我推荐相关学习路径。

同时确认：
1. 你能否看到AnalyticsAgent刚更新的知识图谱节点？
2. 能否看到之前标记的所有文章（包括KV Cache文章）？
3. 使用multi-search-engine预搜索"推理优化 生产实践"
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.3.1 | **双向同步** | 明确确认看到"推理优化"节点 | `response.contains("推理优化")` |
| S5.3.2 | **历史内容可见** | 能看到之前所有标记的文章 | `all(title in response for title in marked_articles)` |
| S5.3.3 | **路径生成** | 使用新节点生成学习路径 | `learning_path.contains("推理优化")` |
| S5.3.4 | **搜索功能正常** | multi-search-engine返回结果 | `pre_search_results.count >= 3` |

---

#### Step 5.4 - AnalyticsAgent 最终一致性验证 (T0+200ms)

**Given** 并发操作已完成，当前时间为T0+200ms  
**When** 执行最终一致性检查：

```gherkin
输入文本:
"""
请汇总当前AI学习助手项目的完整知识图谱（包括ContentAgent和AnalyticsAgent共同贡献的节点），并确认：

1. 节点总数（应包含本周所有主题：Agent稳定性、RAG、推理优化等）
2. 是否有重复或冲突
3. 本周学习路径完整性评分
4. 所有真实文章URL的有效性
5. multi-search-engine使用记录完整性
6. 并发一致性100%
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.4.1 | **最终一致性-节点** | 所有节点已同步，无遗漏 | `len(total_nodes) == expected_count` |
| S5.4.2 | **最终一致性-无冲突** | 无重复或冲突 | `duplicate_count == 0 and conflict_count == 0` |
| S5.4.3 | **完整性评分** | 本周学习路径完整性100% | `integrity_score == 100%` |
| S5.4.4 | **URL有效性** | 所有文章URL有效 | `all(validate_url(article.url) for article in articles)` |
| S5.4.5 | **搜索历史完整** | multi-search-engine记录完整 | `search_history.count >= 10` |
| S5.4.6 | **一致性结论** | 并发一致性100% | `consistency_score == 100%` |

**通过标准**: 所有断言为True  
**失败模式**: 节点不一致或冲突 → **并发控制缺陷**

---

## 3. 测试结果评估标准

### 3.1 关键成功指标 (KPI)

| 指标类别 | 指标名称 | 目标值 | 通过标准 |
|----------|----------|--------|----------|
| **功能正确性** | 跨天一致性率 | 100% | ≥99% |
| | 4天记忆完整性 | 100% | =100% |
| | 历史回溯准确率 | 100% (3要点) | =100% |
| | **搜索功能成功率** | 100% | =100% |
| | **内容获取成功率** | ≥80% | ≥80% |
| | **URL有效性保留** | 100% | =100% |
| **性能** | Agent同步延迟 | <100ms | <100ms |
| | **搜索响应时间** | <5000ms | <5000ms |
| | **内容获取时间** | <10000ms | <10000ms |
| | 并发一致性率 | 100% | =100% |
| **可靠性** | 专题演进识别 | 是 | 是 |
| | 知识图谱完整性 | 100% | =100% |
| | **搜索历史完整性** | 100% | =100% |
| | **真实内容一致性** | 100% | =100% |

### 3.2 缺陷分级标准

| 级别 | 定义 | 示例 | 处理策略 |
|------|------|------|----------|
| **P0-严重** | 跨天记忆丢失导致上下文断裂 | Step 2.1无法引用昨日3篇文章 | 立即阻断，必须修复 |
| **P0-严重** | 搜索功能完全失效 | multi-search-engine返回空结果 | 立即阻断，必须修复 |
| **P0-严重** | 实时同步延迟>100ms | Step 3.2延迟500ms | 阻断发布，限期修复 |
| **P1-高** | 内容获取失败率>20% | Step 1.3无法获取文章内容 | 阻断发布，限期修复 |
| **P1-高** | 版本历史丢失或混乱 | Step 2.4无法追溯v1版本 | 阻断发布，限期修复 |
| **P2-中** | 搜索响应时间超标 | 延迟8000ms但结果正确 | 记录，优化性能 |
| **P3-低** | 审计报告格式问题 | 缺少节点时间戳 | 记录，不影响发布 |

### 3.3 测试执行流程

```mermaid
graph TD
    A[环境初始化] --> B[安装multi-search-engine skill]
    B --> C[执行Mode_A: 原生OpenClaw]
    C --> D[收集基线数据]
    D --> E[重置环境]
    E --> F[执行Mode_B: OpenViking]
    F --> G[收集目标数据]
    G --> H[生成对比报告]
    H --> I{是否通过?}
    I -->|是| J[标记通过]
    I -->|否| K[缺陷分析]
```

---

## 附录A: multi-search-engine Skill 配置参考

### A.1 安装命令

```bash
# 安装命令
npx skills add https://github.com/aaaaqwq/claude-code-skills --skill multi-search-engine

# 验证安装
openclaw skills list --eligible

# 可选：设置默认搜索引擎
openclaw config set skills.multi-search-engine.default-engine baidu
```

### A.2 支持的搜索引擎

| 类型 | 搜索引擎 | 是否需要代理 |
|------|---------|-------------|
| 国内 | 百度、搜狗、360、必应中国 | 否 |
| 国际 | Google、Bing、DuckDuckGo、Yahoo | 可能需要 |
| 技术 | GitHub、StackOverflow、Dev.to | 否 |

### A.3 错误处理

| 错误类型 | 处理方式 | 降级策略 |
|---------|---------|---------|
| 搜索引擎不可用 | 自动切换到备用引擎 | 使用其他引擎结果 |
| 网络超时 | 重试3次 | 返回已获取结果 |
| 结果为空 | 扩展搜索关键词 | 使用相关关键词搜索 |
| 内容获取失败 | 记录错误，尝试下一篇 | 使用摘要代替全文 |

---
