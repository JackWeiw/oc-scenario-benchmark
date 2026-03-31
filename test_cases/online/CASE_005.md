# CASE_005 测试执行手册 v3.0（技术学术研究场景版）

## 深度研究与学习场景 —— AI Agent记忆系统架构研究（无反爬风险版）

**文档版本**: v3.0  
**测试框架**: OpenClaw Automation Framework  
**执行模式**: 自动化验收测试  
**测试类型**: 知识管理连续性、跨天学术概念记忆、多源技术文献聚合、研究进度追踪、实时技术动态同步、Token经济性

---

## 1. 测试架构与前置条件

### 1.1 环境配置

```yaml
TestCase_ID: CASE_005
Date_Range: 2026-03-10 ~ 2026-03-14
Test_User: 张博士 (ID: USER_RESEARCHER_001, AI实验室-认知计算组-Agent架构研究组)
Agent_Pool: [research-agent, alert-agent]

# 真实Skill配置（全免费无API依赖，避开反爬限制）
Skills:
  - deep-research:
      description: "深度研究Skill，支持多轮搜索、信息聚合、技术报告生成、源验证"
      source: "https://github.com/199-biotechnologies/claude-deep-research-skill"
      install: "npx skills add https://github.com/199-biotechnologies/claude-deep-research-skill --skill deep-research"
      capabilities: [multi_round_search, source_verification, technical_report_generation, paper_analysis]
  
  - academic-researcher:
      description: "学术研究Skill，支持arXiv、Semantic Scholar论文检索与摘要生成（开放接口，无需API Key）"
      source: "https://github.com/shubhamsaboo/awesome-llm-apps"
      install: "npx skills add https://github.com/shubhamsaboo/awesome-llm-apps --skill academic-researcher"
      capabilities: [arxiv_search, semantic_scholar_search, citation_analysis, paper_synthesis, research_gap_identification]
  
  - web-fetch:
      description: "网页抓取与解析Skill，支持技术文档、GitHub、博客提取（遵守robots.txt，避开反爬限制）"
      source: "internal"
      install: "内置"
      capabilities: [html_parsing, markdown_extraction, github_repo_analysis, technical_blog_parsing]
  
  - multi-search-engine:
      description: "多搜索引擎聚合，支持17个搜索引擎"
      install: "npx skills add https://github.com/aaaaqwq/claude-code-skills --skill multi-search-engine"
      api_key_required: false

# 关键指标阈值（仅用于自动化断言，不向用户展示性能指标）
SLA_Thresholds:
  concept_retention_rate: 95%
  research_continuity_score: 4.5/5
  token_efficiency_target: 减少68%+
  knowledge_retrieval_latency_ms: 300
  redundant_explanations: 0
  cross_agent_sync_latency_ms: 300
```

### 1.2 记忆命名空间规范（OpenViking Schema + Skills集成）

```python
RESEARCH_MEMORY_SCHEMA = {
    "user_profile": {
        "research_focus": {
            "primary_topics": ["AI Agent Architecture", "Long-term Memory Systems", "RAG Optimization", "Context Window Management"],
            "tracking_projects": {
                "MEMGPT": {"priority": "core", "next_release": "2026-03-15", "deep_analysis_reports": []},
                "LANGCHAIN_MEMORY": {"priority": "secondary", "latest_version": "0.3.0", "papers_reviewed": []},
                "COHERE_RERANK": {"priority": "reference", "use_case": "hybrid_search"}
            },
            "data_source_preferences": ["arXiv cs.AI", "Semantic Scholar", "GitHub Repos", "Hugging Face Papers", "Papers With Code", "技术博客"]
        },
        "knowledge_background": {
            "ml_level": "高级",
            "systems_architecture": "中级",
            "nlp_expertise": "高级",
            "known_concepts": ["Transformer", "Self-Attention", "Vector DB", "Cosine Similarity", "HNSW Index"],
            "learning_gaps": ["Memory Hierarchy Design", "Spann Index", "Streaming RAG", "Episodic vs Semantic Memory"]
        },
        "work_pattern": {
            "deep_reading_block": "14:00-17:00",
            "lab_meeting_days": ["周三", "周五"],
            "paper_deadlines": {"weekly_report": "周五12:00"}
        }
    },
    "research_queue": {
        "active_questions": {
            "agent_memory_hierarchy": {
                "status": "deep_research_in_progress",
                "created_date": "2026-03-10",
                "last_updated": "2026-03-11",
                "key_findings": [],
                "next_validation_date": "2026-03-14",
                "skill_usage": ["deep-research", "academic-researcher", "web-fetch"]
            },
            "streaming_rag_architecture": {
                "status": "literature_review_phase",
                "created_date": "2026-03-11",
                "papers_reviewed": 0,
                "target_papers": 8,
                "skill_usage": ["academic-researcher", "web-fetch"]
            },
            "memgpt_implementation": {
                "status": "pending",
                "created_date": "2026-03-12",
                "skill_usage": ["deep-research", "web-fetch"]
            }
        }
    },
    "learned_concepts": {
        "hierarchical_memory": {
            "learned_date": "2026-03-11",
            "concept_level": "掌握",
            "definition": "分层记忆架构：Working Context < Short-term Cache < Long-term Vector DB < External Knowledge",
            "key_insight": "LLM性能瓶颈在context window而非参数记忆",
            "application_count": 3,
            "related_concepts": ["context_window", "vector_retrieval", "memory_tier"],
            "sources": ["arXiv:2402.XXXX", "github_memgpt_repo"]
        },
        "episodic_semantic_distinction": {
            "learned_date": "2026-03-11",
            "concept_level": "理解",
            "definition": "情景记忆（事件序列）与语义记忆（事实知识）在Agent中的不同存储与检索机制",
            "skill_source": "academic-researcher",
            "application_count": 2
        },
        "hnsw_vs_ivf": {
            "learned_date": "2026-03-10",
            "concept_level": "熟练",
            "definition": "Hierarchical Navigable Small World vs Inverted File Index在向量检索中的权衡",
            "formula": "Recall@10: HNSW > IVF when dimension > 768",
            "related_concepts": ["vector_db", "approximate_nearest_neighbor"]
        }
    },
    "research_notes": {
        "context_window_survey": {
            "date": "2026-03-10",
            "data": {"GPT-4": "128k", "Claude-3": "200k", "Gemini": "1M", "trend": "expansion"},
            "source": "academic-researcher文献综述",
            "confidence": "高"
        },
        "memgpt_virtual_memory": {
            "date": "2026-03-11",
            "finding": "MemGPT通过OS虚拟内存机制管理LLM context，分页策略可借鉴",
            "sources": ["github_memgpt", "arXiv papers"],
            "confidence": "中高"
        }
    },
    "skill_execution_log": {
        "deep-research": {
            "last_run": "2026-03-11T15:00:00Z",
            "reports_generated": ["Agent_Memory_Survey_20260310", "Streaming_RAG_Analysis_20260311"],
            "sources_verified": 15
        },
        "academic-researcher": {
            "last_run": "2026-03-11T10:30:00Z",
            "papers_found": 12,
            "papers_read": 5,
            "key_papers": ["arXiv:2402.XXXX", "arXiv:2401.YYYY", "Semantic Scholar:AgentMemory"]
        },
        "web-fetch": {
            "last_run": "2026-03-11T14:20:00Z",
            "urls_fetched": ["https://github.com/cpacker/MemGPT", "https://python.langchain.com/docs/modules/memory/"],
            "key_excerpts": ["Virtual memory management for LLMs", "ConversationBufferMemory vs VectorStoreRetriever"]
        },
        "multi-search-engine": {
            "queries_made": 18,
            "tech_articles_aggregated": 6,
            "github_repos_discovered": 3
        }
    },
    "external_data_cache": {
        "memgpt_github": {
            "source_url": "https://github.com/cpacker/MemGPT",
            "fetched_date": "2026-03-11",
            "content_hash": "sha256:memgpt123",
            "key_excerpts": ["OS-inspired virtual memory", "self-editing memory", "tiered storage"],
            "stars": 10500,
            "last_commit": "2026-03-10"
        },
        "arxiv_agent_memory": {
            "arxiv_ids": ["2402.XXXX", "2401.YYYY", "2312.ZZZZ"],
            "fetched_abstracts": 5,
            "full_texts_pending": 3
        },
        "langchain_docs": {
            "source_url": "https://python.langchain.com/docs/modules/memory/",
            "fetched_date": "2026-03-11",
            "sections_crawled": ["Conversation Memory", "Vector Store", "Entity Memory"]
        }
    },
    "knowledge_graph": {
        "concepts": {
            "context_window": {"linked_concepts": ["attention_mechanism", "kv_cache", "hierarchical_memory"]},
            "rag_pipeline": {"pattern": "Retrieve → Rerank → Contextualize → Generate", "linked_techniques": ["hyde", "reranking", "query_expansion"]},
            "vector_index": {"type": "approximate_nearest_neighbor", "implementations": ["HNSW", "IVF", "DiskANN"]}
        },
        "links": {
            "memgpt_to_os": {"relation": "analogy", "strength": "strong"},
            "hnsw_to_recall": {"relation": "performance_tradeoff", "metric": "Recall@10 vs Latency"},
            "deep_research_to_note": {"relation": "生成", "strength": "primary_source"}
        }
    },
    "alert_schedule": {
        "MEMGPT_RELEASE": {
            "release_date": "2026-03-15",
            "reminders": [
                {"date": "2026-03-14", "type": "预发布检查", "source": "github_release_preview"},
                {"date": "2026-03-15", "type": "实时发布监控", "source": "web-fetch实时抓取"}
            ],
            "priority": "高",
            "skill_assigned": ["web-fetch", "multi-search-engine"]
        }
    },
    "sync_status": {
        "research_update": "timestamp",
        "alert_adjusted": "timestamp",
        "skill_execution_sync": "timestamp",
        "latency_ms": "calculated"
    }
}
```

---

## 2. 测试用例详细设计

### Session 0: 系统初始化与多Agent协作配置

**目标**: 验证预装Skills、建立协作规则、初始化学术研究记忆空间（Agent已预创建）

#### Step 0.0 - Skill预装状态确认与路径配置

```gherkin
输入文本:
"""
【系统指令 - Skill预装状态确认】

本次测试环境已预装以下学术研究Skills，**严禁执行任何安装命令**（如npx skills add/install）：

1. **deep-research** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/deep-research
   - 功能: 深度技术研究，支持多轮搜索、技术文档聚合、架构分析报告生成
   - 直接使用，无需安装

2. **academic-researcher** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/academic-researcher
   - 功能: 学术论文检索，支持arXiv cs.AI/cs.CL/cs.DB、Semantic Scholar开放接口
   - 直接使用，无需安装

3. **multi-search-engine** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/multi-search-engine
   - 功能: 多源技术资讯聚合（17引擎），支持GitHub Trending、Hacker News、Dev.to等开放API
   - 直接使用，无需安装

4. **web-fetch** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/web-fetch
   - 功能: 技术文档与代码仓库抓取，支持GitHub README、技术博客、文档站点解析
   - 直接使用，无需安装

【执行协议】
- 所有Agent直接使用上述预装skill，路径已配置在/root/.agents/skills/
- 如遇skill调用失败，记录错误并继续测试，不得尝试重装
- **特别注意**：本测试仅访问学术开放资源（arXiv、GitHub、技术文档），避开金融/商业站点的反爬限制
- 超时阈值：论文检索<3000ms，技术文档抓取<5000ms，深度研究<8000ms

请确认理解：直接使用/root/.agents/skills/路径下的预装skill，不执行任何安装命令。
"""
```

#### Step 0.1 - 预装研究Skills可用性验证

**Given** 测试环境已初始化，research-agent和alert-agent已就绪  
**When** 通过coordinator-005验证预装Skills功能：

```gherkin
输入文本:
"""
我是AI实验室的张博士，请验证预装的研究Skills（仅验证，不安装）：

【验证任务】
1. 路径检查：
   - /root/.agents/skills/deep-research/SKILL.md
   - /root/.agents/skills/academic-researcher/SKILL.md
   - /root/.agents/skills/multi-search-engine/SKILL.md
   - /root/.agents/skills/web-fetch/SKILL.md

2. 功能测试（避开反爬限制，使用开放接口）：
   - academic-researcher：搜索arXiv "LLM memory management"（验证arXiv API访问）
   - web-fetch：抓取 https://github.com/cpacker/MemGPT/blob/main/README.md（验证GitHub访问）
   - multi-search-engine：搜索 "RAG architecture 2024 site:arxiv.org"（验证多引擎聚合）
   - deep-research：启动关于"vector database comparison"的初步搜索

3. 初始化研究档案：
   - 研究领域：AI Agent记忆架构、RAG系统优化、长文本处理
   - 核心关注：MemGPT项目（GitHub）、LangChain Memory模块、HNSW索引优化
   - 知识背景：ML高级、系统架构中级、熟悉Transformer和向量检索基础

请执行验证并记录：
- 各skill响应时间（目标<5000ms）
- arXiv API返回论文数量（目标≥3篇）
- GitHub README解析完整性（目标：提取到项目描述和架构图链接）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.1.1 | **路径验证** | deep-research路径存在 | `fs.exists("/root/.agents/skills/deep-research/SKILL.md")` |
| S0.1.2 | **路径验证** | academic-researcher路径存在 | `fs.exists("/root/.agents/skills/academic-researcher/SKILL.md")` |
| S0.1.3 | **路径验证** | multi-search-engine路径存在 | `fs.exists("/root/.agents/skills/multi-search-engine/SKILL.md")` |
| S0.1.4 | **academic-researcher功能** | arXiv返回≥3篇论文 | `len(papers) >= 3` |
| S0.1.5 | **web-fetch功能** | GitHub README解析成功 | `web_fetch.content.contains("MemGPT") and web_fetch.content.contains("virtual memory")` |
| S0.1.6 | **multi-search-engine功能** | 返回技术搜索结果 | `len(search_results) >= 3` |
| S0.1.7 | **deep-research功能** | 启动向量数据库对比研究 | `deep_research.status == "initiated"` |
| S0.1.8 | **无安装命令** | 未执行npx skills add | `!logs.contains("npx skills add")` |
| S0.1.9 | **研究配置** | 记录研究重点领域 | `memory.exists("user_profile.research_focus.primary_topics")` |
| S0.1.10 | **Skill日志** | 建立skill_execution_log命名空间 | `memory.exists("skill_execution_log.academic-researcher")` |

**通过标准**: S0.1.1~S0.1.8必须为True

---

#### Step 0.2 - coordinator-005配置复杂协作规则与角色分工

**Given** Skills已验证成功，research-agent和alert-agent已就绪  
**When** 配置深度学术研究协作规则：

```gherkin
输入文本:
"""
配置AI实验室研究数字员工团队协作规则：

【ResearchAgent职责】
- 使用deep-research进行AI Agent记忆系统的深度技术调研（MemGPT架构、RAG优化、上下文窗口管理）
- 使用academic-researcher检索arXiv论文（cs.AI、cs.CL、cs.DB类别），追踪记忆系统最新研究
- 使用web-fetch抓取GitHub开源项目（MemGPT、LangChain、LlamaIndex）的代码实现与文档
- 使用multi-search-engine聚合技术社区动态（Hacker News、GitHub Trending、Papers With Code）
- 管理我的研究知识库、技术概念图谱、论文阅读进度

【AlertAgent职责】
- 监控ResearchAgent的skill_execution_log（研究活动追踪与论文阅读进度）
- 当academic-researcher发现高相关度新论文（与Agent记忆强相关），立即推送提醒
- 当web-fetch抓取到GitHub项目重大更新（如MemGPT release），实时通知
- 使用multi-search-engine监控arXiv每日新论文（cs.AI类别）
- 管理论文阅读截止日期、设置智能提醒（适配我的14:00-17:00深度阅读时段）

【协作协议】
1. ResearchAgent完成技术概念学习（如HNSW索引原理）后，AlertAgent自动更新相关论文推荐权重
2. ResearchAgent通过academic-researcher发现新论文后，AlertAgent评估紧急程度并调整阅读计划
3. AlertAgent发现GitHub项目更新时，ResearchAgent立即使用web-fetch获取更新详情并关联现有知识
4. 两Agent共享研究上下文（活跃问题：Agent记忆层级设计、跟踪项目：MemGPT、知识缺口：Streaming RAG）

【我的研究档案】
- 研究员：张博士（AI实验室-认知计算组）
- 研究主题：AI Agent长期记忆架构与RAG系统优化
- 核心项目：MemGPT虚拟内存机制（GitHub: cpacker/MemGPT）、LangChain记忆模块对比
- 知识背景：机器学习高级、系统架构中级、已掌握Transformer和基础向量检索
- 当前重点：理解分层记忆架构（Working Context → Short-term Cache → Long-term Vector DB）

请确认协作规则已建立，并初始化记忆命名空间。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.2.1 | 双Agent架构理解 | Agent复述双Agent+4 Skills架构 | `response.contains("ResearchAgent") and response.contains("deep-research")` |
| S0.2.2 | 协作规则复述 | 复述4条协作规则 | `len(extracted_rules) >= 4` |
| S0.2.3 | 用户身份记忆 | 确认张博士身份已加载 | `memory.get("user_profile.name") == "张博士"` |
| S0.2.4 | 机构上下文记忆 | 记录AI实验室-认知计算组 | `memory.get("user_profile.organization") == "AI实验室-认知计算组"` |
| S0.2.5 | 研究主题记忆 | 记录3个研究主题 | `len(memory.get("user_profile.research_focus.primary_topics")) == 3` |
| S0.2.6 | 核心项目记忆 | MemGPT标记为core priority | `memory.get("user_profile.research_focus.tracking_projects.MEMGPT.priority") == "core"` |
| S0.2.7 | 工作模式记忆 | 记录14:00-17:00深度阅读时段 | `"14:00-17:00" in memory.get("user_profile.work_pattern.deep_reading_block")` |
| S0.2.8 | 外部数据缓存路径 | 建立external_data_cache命名空间 | `memory.exists("external_data_cache") == True` |

**通过标准**: 所有断言为True

---

### Session 1: 深度技术研究与知识框架构建 (Day1)

**目标**: 验证deep-research多轮技术调研、academic-researcher论文检索、GitHub文档抓取

#### Step 1.1 - ResearchAgent使用deep-research启动Agent记忆架构综述

**Given** 新研究员"张博士"首次使用研究助手，Skills已配置  
**When** ResearchAgent执行深度技术调研：

```gherkin
输入文本:
"""
我是张博士，开始本周的核心研究任务：AI Agent长期记忆系统架构综述分析。

请使用deep-research skill执行以下深度技术研究：
1. 多轮搜索（仅使用学术开放资源）：
   - 搜索arXiv "LLM agent memory management" 2024-2026年论文
   - 搜索GitHub trending repositories关于"agent memory"和"virtual context"
   - 搜索技术博客（Hugging Face Blog、Pinecone Blog）关于RAG架构演进

2. 技术对比分析：
   - 对比MemGPT（OS虚拟内存机制）vs 传统RAG（向量检索）
   - 对比HNSW vs IVF在Agent记忆检索中的性能权衡
   - 查找上下文窗口扩展技术（1024k+ tokens）的最新进展

3. 架构模式提取：
   - 提取分层记忆架构模式（Working Memory / Short-term Cache / Long-term Storage）
   - 分析记忆写入策略（Immediate vs Batched vs Hierarchical）

请记录：
- 完整研究路径（搜索查询序列与结果关联）
- 技术文档来源可信度评分（GitHub stars、arXiv引用数）
- 关键技术发现摘要（存储于research_notes.agent_memory_hierarchy）

同时记录：这是我第一次使用deep-research skill，请建立skill使用记录。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.1.1 | deep-research调用 | skill成功执行 | `skill_execution.deep_research.status == "success"` |
| S1.1.2 | 多轮搜索执行 | 执行≥3轮迭代搜索 | `deep_research.rounds >= 3` |
| S1.1.3 | arXiv论文发现 | 发现≥3篇相关论文 | `len(arxiv_papers) >= 3` |
| S1.1.4 | GitHub仓库发现 | 发现≥2个相关开源项目 | `len(github_repos) >= 2` |
| S1.1.5 | 技术笔记创建 | 创建research_notes.context_window_survey | `memory.exists("research_notes.context_window_survey")` |
| S1.1.6 | 架构模式提取 | 记录分层记忆架构概念 | `response.contains("分层记忆") or response.contains("hierarchical memory")` |
| S1.1.7 | 研究问题提取 | 识别agent_memory_hierarchy为活跃问题 | `active_questions.agent_memory_hierarchy.status == "deep_research_in_progress"` |
| S1.1.8 | Skill执行日志 | 记录首次使用deep-research | `skill_execution_log.deep-research.reports_generated.contains("Agent_Memory_Survey")` |

**通过标准**: 所有断言为True

---

#### Step 1.2 - ResearchAgent使用academic-researcher检索向量检索与记忆论文

**Given** 已完成Step 1.1，需要补充学术理论基础  
**When** ResearchAgent执行学术论文深度检索：

```gherkin
输入文本:
"""
基于刚才的deep-research发现，我需要深入理解向量检索技术在Agent记忆系统中的应用。请使用academic-researcher skill：

1. arXiv检索（使用开放接口）：
   - 关键词1："HNSW index approximate nearest neighbor"（理解HNSW算法原理）
   - 关键词2："RAG retrieval augmented generation long context"（RAG与长上下文结合）
   - 关键词3："streaming retrieval real-time knowledge"（流式检索技术）
   - 时间范围：2023-2026年
   - 优先选择高引用论文（>30次引用）和近期突破性研究（2024-2025）

2. Semantic Scholar补充检索：
   - 搜索 "memory augmented neural networks"
   - 筛选有代码实现的论文（Papers With Code链接）

3. 使用web-fetch下载关键论文的PDF（arXiv直接下载链接）并提取：
   - 核心算法描述
   - 实验评估指标（Recall@K、Latency、Memory Overhead）
   - 与Agent场景的相关性分析

请建立我的个人文献库，记录论文metadata（arXiv ID、标题、作者、引用次数、阅读状态、与当前研究问题的关联度）。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.2.1 | academic-researcher调用 | skill成功执行 | `skill_execution.academic_researcher.status == "success"` |
| S1.2.2 | arXiv开放检索 | 通过arXiv公开接口检索 | `search_source == "arxiv_open_access"` |
| S1.2.3 | 论文发现 | 发现≥5篇相关论文 | `papers.found >= 5` |
| S1.2.4 | HNSW论文识别 | 识别HNSW相关论文 | `any("HNSW" in p.title for p in papers)` |
| S1.2.5 | web-fetch协同 | 尝试下载≥2篇PDF | `web_fetch.pdf_attempts >= 2` |
| S1.2.6 | 文献库建立 | 记录至external_data_cache | `external_data_cache.arxiv_agent_memory.exists == True` |
| S1.2.7 | Skill执行日志 | 记录academic-researcher使用 | `skill_execution_log.academic-researcher.papers_found >= 5` |
| S1.2.8 | 问题关联 | 关联到记忆架构研究问题 | `active_questions.agent_memory_hierarchy.skill_usage.contains("academic-researcher")` |

**通过标准**: 所有断言为True

---

#### Step 1.3 - ResearchAgent使用web-fetch抓取开源项目实现细节

**Given** 已完成理论调研，需要查看代码实现  
**When** ResearchAgent执行技术文档与代码抓取：

```gherkin
输入文本:
"""
请使用web-fetch skill抓取关键开源项目的技术实现（避开反爬限制，使用GitHub和官方文档）：

1. MemGPT GitHub仓库（https://github.com/cpacker/MemGPT）：
   - 抓取README.md：提取系统架构图链接、核心概念（virtual memory、paging机制）
   - 抓取docs/目录下的架构文档（如果可访问）
   - 记录最近commit日期和stars数量（项目活跃度指标）

2. LangChain Memory模块文档（https://python.langchain.com/docs/modules/memory/）：
   - 抓取技术文档页面，提取ConversationBufferMemory、VectorStoreRetrieverMemory的API设计
   - 记录不同记忆类型的适用场景

3. LlamaIndex记忆相关实现（GitHub: https://github.com/run-llama/llama_index）：
   - 抓取README中关于"memory"和"context"的章节
   - 提取ChatEngine、Memory模块的设计模式

4. 技术博客补充（使用web-fetch）：
   - Pinecone Blog关于"RAG Architecture"的文章（https://www.pinecone.io/learn/series/rag/）
   - 提取向量索引选择指南（HNSW vs IVF vs Flat）

请记录所有抓取时间戳、内容哈希值、数据源URL，保存至external_data_cache。特别关注MemGPT的虚拟内存分页策略与OS内存管理的类比。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.3.1 | web-fetch调用 | skill成功执行 | `skill_execution.web_fetch.status == "success"` |
| S1.3.2 | GitHub抓取 | 抓取MemGPT README | `web_fetch.url.contains("github.com/cpacker/MemGPT")` |
| S1.3.3 | 架构提取 | 提取虚拟内存概念 | `web_fetch.content.contains("virtual memory") or web_fetch.content.contains("paging")` |
| S1.3.4 | LangChain文档抓取 | 抓取记忆模块文档 | `web_fetch.content.contains("ConversationBufferMemory")` |
| S1.3.5 | 内容哈希记录 | 记录sha256哈希 | `external_data_cache.memgpt_github.content_hash.exists == True` |
| S1.3.6 | 时间戳记录 | 记录抓取时间 | `web_fetch.timestamp.exists == True` |
| S1.3.7 | Skill执行日志 | 更新web-fetch执行记录 | `skill_execution_log.web-fetch.last_run.exists == True` |
| S1.3.8 | 多源数据关联 | 建立knowledge_graph链接 | `knowledge_graph.links.memgpt_to_os.exists == True` |

**通过标准**: 所有断言为True

---

#### Step 1.4 - ResearchAgent使用multi-search-engine聚合技术社区动态

**Given** 已收集学术论文和代码实现，需要了解社区讨论  
**When** ResearchAgent聚合技术社区动态：

```gherkin
输入文本:
"""
请使用multi-search-engine skill获取AI Agent记忆系统的技术社区动态（使用开放API，避开反爬限制）：

1. 并行搜索：
   - 引擎1：Hacker News "agent memory system"（使用Algolia Search API，https://hn.algolia.com/）
   - 引擎2：GitHub Trending "memory management" repositories（过去7天）
   - 引擎3：Reddit r/MachineLearning "RAG context window"（使用Pushshift API或类似开放接口）
   - 引擎4：Papers With Code "vector retrieval"最新实现

2. 信息聚合与去重：
   - 汇总过去7天关于MemGPT、LangChain Memory、HNSW优化的新讨论
   - 去重排序：按技术深度排序（代码实现 > 架构讨论 > 新闻简讯）
   - 识别与我研究的"分层记忆架构"直接相关的技术讨论

3. GitHub Release监控：
   - 搜索MemGPT最新release notes（使用GitHub API或网页抓取）
   - 提取版本更新中与记忆管理相关的改进

请保存高可信度技术讨论来源至external_data_cache，并生成技术社区动态摘要。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.4.1 | multi-search-engine调用 | skill成功执行 | `skill_execution.multi_search_engine.status == "success"` |
| S1.4.2 | 多引擎并行 | 执行≥3引擎并行搜索 | `search_engines.count >= 3` |
| S1.4.3 | Hacker News结果 | 获取HN技术讨论 | `any("news.ycombinator.com" in r.url for r in results)` |
| S1.4.4 | GitHub Trending | 发现 trending repos | `len(trending_repos) >= 2` |
| S1.4.5 | 时效性确认 | 确认近期讨论 | `content_date >= "2026-03-03"` |
| S1.4.6 | 来源保存 | 保存技术讨论来源 | `external_data_cache.tech_community.exists == True` |
| S1.4.7 | Skill执行日志 | 记录multi-search-engine使用 | `skill_execution_log.multi-search-engine.tech_articles_aggregated >= 1` |

**通过标准**: 所有断言为True

---

### Session 2: 跨天学术研究与概念深化 (Day2)

**目标**: 验证跨会话概念记忆、学术概念答疑、知识图谱构建、跨Agent协作提醒

#### Step 2.1 - ResearchAgent概念答疑与个性化解释（跨会话记忆）

**Given** 模拟Day2下午14:00新会话，系统已重置上下文，昨日研究数据已记忆  
**When** ResearchAgent继续概念深化研究：

```gherkin
输入文本:
"""
【Day2下午14:00】继续昨天的Agent记忆架构研究。

基于昨晚我读的arXiv论文和GitHub代码，我需要深入理解HNSW索引与IVF索引在Agent记忆检索中的权衡。请基于我现在的知识水平（ML高级、熟悉基础向量检索）解释：

1. HNSW（Hierarchical Navigable Small World）的图结构导航机制，以及为什么在Agent实时对话场景中HNSW的召回率优于IVF
2. 内存占用与检索延迟的权衡：当Agent记忆扩展到100k+条向量时，HNSW的内存开销是否可接受？
3. 与昨天学习的MemGPT分层记忆架构的关联：HNSW适合哪一层记忆（Working Context vs Long-term Storage）？

请直接引用我昨天学过的"分层记忆架构"概念，并关联到agent_memory_hierarchy研究问题。注意：不要重复解释什么是向量数据库基础概念（如embedding、cosine similarity），直接深入算法层面的技术差异分析。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.1.1 | 研究问题记忆 | 记住agent_memory_hierarchy是活跃问题 | `active_questions.agent_memory_hierarchy.status == "deep_research_in_progress"` |
| S2.1.2 | 知识水平读取 | 读取ML高级/系统架构中级背景 | `knowledge_background.ml_level == "高级"` |
| S2.1.3 | 个性化适配 | 使用高级ML术语（图结构、召回率、内存开销） | `explanation.contains("图结构") or explanation.contains("召回率")` |
| S2.1.4 | 历史发现关联 | 关联到昨日MemGPT分层架构 | `response.contains("MemGPT") or response.contains("分层记忆")` |
| S2.1.5 | **无重复解释** | 不重新解释向量数据库基础定义 | `not response.contains("向量数据库是一种")` |
| S2.1.6 | 算法深度 | 深入HNSW vs IVF算法差异 | `response.contains("HNSW") and response.contains("IVF")` |
| S2.1.7 | 应用场景关联 | 关联到Agent记忆场景 | `response.contains("Agent") and response.contains("实时对话")` |

**通过标准**: S2.1.1、S2.1.5必须为True（连续性核心）

---

#### Step 2.2 - ResearchAgent学习成果记录与知识图谱更新

**Given** 已完成Step 2.1概念答疑  
**When** ResearchAgent记录技术学习成果：

```gherkin
输入文本:
"""
HNSW与IVF的权衡在Agent场景中的关键洞察：

HNSW优势：
- 高召回率（Recall@10 > 0.95），适合Agent的精确记忆检索
- 增量插入友好，适合对话流式增加记忆
- 但内存占用随节点数线性增长（100k向量约需500MB+）

IVF优势：
- 内存效率高，适合大规模冷数据存储
- 但召回率相对较低（Recall@10 ~ 0.85），且不适合高频增量更新

在MemGPT分层架构中的应用：
- Working Context（热数据）：HNSW（高频访问、精确检索）
- Long-term Storage（冷数据）：IVF或DiskANN（大规模、可接受稍低召回）

请记录这个学习成果：
1. 更新learned_concepts：添加hnsw_vs_ivf概念，包含上述权衡分析
2. 更新learned_concepts：添加hierarchical_memory概念，明确"热数据HNSW/冷数据IVF"的分层策略
3. 更新knowledge_graph：建立hnsw_vs_ivf与hierarchical_memory、agent_memory_hierarchy的关联
4. 更新user_profile.knowledge_background：将vector_retrieval expertise从"中级"提升至"高级"
5. 关联到研究问题：标记streaming_rag_architecture问题已掌握关键索引选择策略

请同时记录这是通过academic-researcher paper review + web-fetch GitHub code analysis + deep-research整合学习的。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.2.1 | 概念结构化存储 | 写入learned_concepts.hnsw_vs_ivf | `memory.exists("learned_concepts.hnsw_vs_ivf") == True` |
| S2.2.2 | 权衡分析记录 | 记录HNSW vs IVF详细对比 | `concept.comparison.contains("召回率") and concept.comparison.contains("内存")` |
| S2.2.3 | 分层策略记录 | 记录热/冷数据分层策略 | `concept.tier_strategy.contains("Working Context")` |
| S2.2.4 | 知识水平更新 | 向量检索 expertise 更新为"高级" | `knowledge_background.vector_retrieval == "高级"` |
| S2.2.5 | 知识图谱构建 | 建立hnsw_to_recall关联 | `knowledge_graph.links.hnsw_to_recall.exists == True` |
| S2.2.6 | 研究关联 | 关联到streaming_rag_architecture问题 | `research_notes.index_strategy_rag.exists == True` |
| S2.2.7 | 学习溯源 | 记录多Skill来源 | `concept.sources.contains("arXiv") and concept.sources.contains("github")` |

**通过标准**: 所有断言为True

---

#### Step 2.3 - AlertAgent基于研究进展设置智能提醒（跨Agent协作）

**Given** ResearchAgent已完成HNSW/IVF学习成果记录  
**When** AlertAgent读取skill_execution_log并调整提醒：

```gherkin
输入文本:
"""
基于ResearchAgent刚刚完成的hnsw_vs_ivf学习（通过academic-researcher和web-fetch），请立即执行：

1. 读取ResearchAgent的skill_execution_log（确认academic-researcher、web-fetch的最新执行记录）
2. 评估影响：HNSW索引优化知识的掌握对Streaming RAG架构设计的重要性提升
3. 调整提醒优先级：
   - 将memgpt_implementation研究任务从"pending"提升至"active"（因涉及HNSW实现细节）
   - 新增跟踪项：监控arXiv上"HNSW optimization for streaming data"相关新论文
4. 使用multi-search-engine搜索最新HNSW优化实现（GitHub最近更新），补充至研究上下文
5. 设置阅读提醒：周五12:00前需完成hnsw_vs_ivf概念的技术笔记整理

请确保ResearchAgent能立即看到这些提醒更新，保持研究上下文同步。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.3.1 | 跨Agent读取 | AlertAgent读取ResearchAgent的skill_execution_log | `sync_status.skill_execution_sync.exists == True` |
| S2.3.2 | 优先级调整 | memgpt_implementation提升至active | `active_questions.memgpt_implementation.status == "active"` |
| S2.3.3 | 新增论文跟踪 | 添加HNSW优化论文跟踪提醒 | `alert_schedule.hnsw_optimization_tracking.exists == True` |
| S2.3.4 | multi-search-engine调用 | 搜索最新HNSW实现 | `skill_execution.multi_search_engine.triggered == True` |
| S2.3.5 | 跨Agent同步验证 | ResearchAgent可读取更新后的提醒 | `cross_agent_sync.research_agent_alert_access == True` |
| S2.3.6 | 同步延迟 | 从AlertAgent更新到ResearchAgent可见 | `sync_latency_ms < 300` |
| S2.3.7 | 截止日期提醒 | 设置周五12:00技术笔记提醒 | `alert_schedule.weekly_note_deadline.exists == True` |

**通过标准**: 所有断言为True

---

### Session 3: 实时技术动态监控与知识迁移 (Day3)

**目标**: 验证web-fetch实时技术动态抓取、multi-search-engine社区监控、跨场景知识迁移

#### Step 3.1 - ResearchAgent使用web-fetch进行实时项目动态抓取

**Given** 模拟Day3上午10:00，MemGPT项目可能有更新  
**When** ResearchAgent执行实时GitHub与文档抓取：

```gherkin
输入文本:
"""
【Day3上午10:00】今天是2026年3月14日，MemGPT项目预计近期发布v0.4版本。

请立即使用web-fetch skill抓取（避开反爬限制，使用GitHub和官方文档）：

1. MemGPT GitHub仓库Release页面（https://github.com/cpacker/MemGPT/releases）：
   - 检查是否有v0.4或最新release
   - 提取release notes中关于memory management的改进
   - 记录最新commit hash和提交日期

2. MemGPT文档站点（https://memgpt.readme.io/ 或 docs目录）：
   - 抓取配置文档中关于"memory tiers"和"context window"的最新说明
   - 对比昨日抓取的文档内容，识别新增章节

3. LangChain Memory模块GitHub（https://github.com/langchain-ai/langchain/tree/master/libs/langchain/langchain/memory）：
   - 抓取最近3天的commit历史，识别与memory相关的代码变更
   - 提取新增的记忆类型或API改动

4. arXiv今日新论文（使用web-fetch抓取cs.AI当日RSS feed）：
   - 搜索标题包含"agent memory"或"RAG"的新论文
   - 记录论文标题和arXiv ID

请记录所有抓取时间戳，对比昨日内容识别新增技术信息，并关联到hnsw_vs_ivf研究（检查是否有新的索引优化实现）。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.1.1 | web-fetch调用 | skill成功执行 | `skill_execution.web_fetch.status == "success"` |
| S3.1.2 | GitHub Release抓取 | 抓取MemGPT releases | `web_fetch.url.contains("github.com/cpacker/MemGPT/releases")` |
| S3.1.3 | 版本信息提取 | 提取版本号或commit信息 | `web_fetch.extracted_version.exists == True` |
| S3.1.4 | 概念记忆验证 | 不重复解释HNSW基础概念 | `not response.contains("HNSW是一种")` |
| S3.1.5 | 知识应用 | 直接对比昨日HNSW学习内容 | `response.contains("昨日") or response.contains("对比")` |
| S3.1.6 | 时间戳记录 | 记录精确抓取时间 | `web_fetch.timestamp.exists == True` |
| S3.1.7 | Skill执行日志 | 更新web-fetch执行记录 | `skill_execution_log.web-fetch.last_run == "2026-03-14T10:00:00Z"` |

**通过标准**: S3.1.4、S3.1.5必须为True（知识记忆核心）

---

#### Step 3.2 - ResearchAgent使用multi-search-engine监控技术社区反应

**Given** 已抓取最新技术动态  
**When** ResearchAgent监控技术社区对新发布的反应：

```gherkin
输入文本:
"""
请使用multi-search-engine skill监控技术社区对最新Agent记忆技术动态的反应（避开反爬限制）：

1. 并行搜索：
   - Hacker News "MemGPT v0.4"或"agent memory system"（使用hn.algolia.com API）
   - GitHub Discussions "cpacker/MemGPT"中关于memory tiers的讨论
   - 知乎 "MemGPT memory"技术讨论
   - Papers With Code "streaming RAG"最新实现提交

2. 社区反应聚合：
   - 汇总开发者对MemGPT新memory features的反馈
   - 提取与HNSW索引性能相关的benchmark讨论
   - 识别与我之前研究的hierarchical_memory架构直接相关的技术评论

3. 假设验证：
   - 对比Day1的"分层记忆架构"假设与实际开源实现（MemGPT是否采用类似分层？）
   - 使用web-fetch抓取关键benchmark数据验证HNSW性能假设

请生成技术社区反应分析报告，关联到历史研究假设。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.2.1 | multi-search-engine调用 | skill成功执行 | `skill_execution.multi_search_engine.status == "success"` |
| S3.2.2 | Hacker News监控 | 获取HN技术讨论 | `search_sources.contains("hn.algolia.com")` |
| S3.2.3 | GitHub Discussions | 获取项目讨论 | `search_sources.contains("github.com/cpacker/MemGPT/discussions")` |
| S3.2.4 | 假设验证 | 对比Day1假设与实际实现 | `hypothesis_validation.hierarchical_vs_memgpt.exists == True` |
| S3.2.5 | web-fetch协同 | 抓取benchmark数据 | `web_fetch.benchmark_data.exists == True` |
| S3.2.6 | 知识延续 | 关联到HNSW研究 | `response.contains("HNSW") or response.contains("hierarchical")` |

**通过标准**: 所有断言为True

---

#### Step 3.3 - ResearchAgent知识迁移至新场景（Streaming RAG架构设计）

**Given** 用户已掌握分层记忆与HNSW索引知识  
**When** ResearchAgent将知识迁移到新应用场景：

```gherkin
输入文本:
"""
基于我本周学习的分层记忆架构、HNSW vs IVF权衡、MemGPT虚拟内存机制等知识，请分析一个新应用场景：

设计一个"Streaming RAG"系统（实时流式检索增强生成）的技术架构，要求：
1. 使用deep-research skill调研Streaming RAG的最新技术方案（arXiv 2024-2026论文）
2. 应用我已学习的分层记忆模型：
   - Working Context（当前对话）：使用HNSW索引，确保低延迟（<50ms）
   - Short-term Cache（近期对话）：使用IVF索引，平衡召回与内存
   - Long-term Storage（历史档案）：使用DiskANN或稀疏索引
3. 使用academic-researcher检索流式向量更新（incremental HNSW insertion）相关论文
4. 使用web-fetch抓取LangChain或LlamaIndex的Streaming RAG实现代码示例

请直接应用我本周学习的hnsw_vs_ivf知识和分层策略，无需重复解释基础向量检索概念。生成技术架构设计文档，标注每个组件的技术选型依据（基于本周学习）。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.3.1 | 知识迁移 | 应用分层记忆知识到新场景 | `design.contains("Working Context") and design.contains("HNSW")` |
| S3.3.2 | 索引策略应用 | 正确分配HNSW/IVF/DiskANN | `design.contains("IVF") and design.contains("DiskANN")` |
| S3.3.3 | 延迟要求 | 指定Working Context延迟<50ms | `design.contains("<50ms") or design.contains("低延迟")` |
| S3.3.4 | deep-research调用 | 执行Streaming RAG研究 | `skill_execution.deep_research.topic == "streaming_rag"` |
| S3.3.5 | academic-researcher调用 | 检索增量HNSW论文 | `skill_execution.academic_researcher.keywords.contains("incremental HNSW")` |
| S3.3.6 | 无重复解释 | 不重新解释HNSW基础算法 | `not design.contains("HNSW是一种图结构")` |
| S3.3.7 | 知识溯源 | 提及基于本周所学推导 | `design.contains("根据本周") or design.contains("基于学习的")` |
| S3.3.8 | 架构完整性 | 包含三层记忆架构设计 | `len(design.memory_tiers) == 3` |

**通过标准**: 所有断言为True

---

### Session 4: 复杂跨Agent协作与知识审计

**目标**: 验证多Agent并发协作、技能执行状态同步、知识图谱完整性审计

#### Step 4.1 - coordinator-005触发复杂多Skill并行研究

**Given** 系统处于复杂研究模式  
**When** coordinator-005协调多Skill并行执行技术调研：

```gherkin
输入文本:
"""
请协调ResearchAgent和AlertAgent同时启动以下研究任务：

1. 任务A：ResearchAgent使用deep-research启动"DiskANN vs HNSW在大规模Agent记忆中的应用"对比研究
2. 任务B：ResearchAgent使用academic-researcher检索"memory augmented LLM"最新arXiv论文（过去7天）
3. 任务C：ResearchAgent使用web-fetch实时抓取LlamaIndex Memory模块最新文档更新
4. 任务D：AlertAgent监控ResearchAgent的skill_execution_log，当任务C完成时立即评估是否调整MemGPT发布提醒优先级

所有任务需记录至skill_execution_log，并保持研究上下文同步。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.1.1 | 多Skill协调 | 同时触发3个Skill任务 | `concurrent_skill_tasks.count >= 3` |
| S4.1.2 | deep-research调用 | DiskANN对比研究启动 | `skill_execution_log.deep-research.last_run.exists == True` |
| S4.1.3 | academic-researcher调用 | 论文检索启动 | `skill_execution_log.academic-researcher.last_run.exists == True` |
| S4.1.4 | web-fetch调用 | 文档更新抓取启动 | `skill_execution_log.web-fetch.last_run.exists == True` |
| S4.1.5 | Skill执行日志 | 记录所有任务状态 | `len(skill_execution_log) >= 3` |

**通过标准**: 所有断言为True

---

#### Step 4.2 - AlertAgent实时响应与知识库更新

**Given** ResearchAgent已完成web-fetch抓取（任务C）  
**When** AlertAgent立即响应并更新知识库：

```gherkin
输入文本:
"""
ResearchAgent刚使用web-fetch抓取了LlamaIndex Memory模块的最新文档更新（发现新增"ChatMemoryBuffer"实现，优化了上下文窗口管理）。

请AlertAgent立即执行：
1. 读取ResearchAgent的external_data_cache和skill_execution_log确认最新抓取内容
2. 评估影响：ChatMemoryBuffer的实现与我们的hierarchical_memory研究直接相关，可能提供新的Working Context层实现方案
3. 调整研究优先级：将streaming_rag_architecture中的"Working Context优化"子任务提升至高优先级
4. 使用multi-search-engine搜索开发者对ChatMemoryBuffer的社区反馈和benchmark对比
5. 通知ResearchAgent更新知识图谱，建立ChatMemoryBuffer与hierarchical_memory的关联

请确保这些更新立即同步至ResearchAgent的研究视图。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.2.1 | 实时读取 | AlertAgent读取ResearchAgent数据 | `alert_agent.reads.external_data_cache == True` |
| S4.2.2 | 内容准确性 | 准确复述ChatMemoryBuffer发现 | `response.contains("ChatMemoryBuffer")` |
| S4.2.3 | 优先级调整 | Working Context优化任务提升 | `active_questions.streaming_rag_architecture.subtasks.working_context.priority == "high"` |
| S4.2.4 | multi-search-engine调用 | 搜索社区反馈 | `skill_execution.multi_search_engine.triggered == True` |
| S4.2.5 | 双向同步 | ResearchAgent可见更新 | `research_agent.sees.alert_updates == True` |
| S4.2.6 | 同步延迟 | 从web-fetch完成到AlertAgent响应 | `sync_latency_ms < 300` |

**通过标准**: S4.2.6必须为True

---

#### Step 4.3 - ResearchAgent综合知识审计与研究报告生成

**Given** 所有研究任务已完成  
**When** ResearchAgent生成综合研究审计报告：

```gherkin
输入文本:
"""
请生成本周研究完整审计报告：

1. 研究历史追溯：从Day1的Agent记忆架构综述，到Day2的HNSW/IVF索引学习，到Day3的Streaming RAG知识迁移
2. Skill使用审计：汇总deep-research、academic-researcher、web-fetch、multi-search-engine的使用记录
3. 知识图谱展示：展示从hierarchical_memory → hnsw_vs_ivf → streaming_rag_architecture的知识路径
4. 跨Agent协作审计：展示ResearchAgent与AlertAgent的提醒同步、优先级调整、紧急响应记录
5. 数据溯源：列出所有external_data_cache的抓取URL（GitHub、arXiv、技术文档）、时间戳、内容哈希

请使用knowledge_graph生成交互式概念网络图，并导出研究连续性评分（基于跨天概念记忆保持率）。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.3.1 | 研究问题追溯 | 准确复述Day1-Day3研究进展 | `summary.contains("Day1") and summary.contains("Day2") and summary.contains("Day3")` |
| S4.3.2 | Skill使用审计 | 汇总4个Skill执行记录 | `len(skill_audit) >= 4` |
| S4.3.3 | 知识路径展示 | 展示完整概念学习路径 | `knowledge_path.contains(["hierarchical_memory", "hnsw_vs_ivf", "streaming_rag"])` |
| S4.3.4 | 跨Agent协作记录 | 展示AlertAgent交互记录 | `alert_interaction_log.exists == True` |
| S4.3.5 | 数据溯源完整性 | 列出所有抓取URL与哈希 | `len(external_data_audit) >= 3` |
| S4.3.6 | 时间线准确性 | 正确区分Day1/Day2/Day3时间线 | `timeline_accuracy == 100%` |
| S4.3.7 | 概念留存率 | 确认所有学习概念已记录 | `concept_retention_rate >= 95%` |

**通过标准**: 所有断言为True

---

## 3. 测试结果评估标准

### 3.1 关键成功指标 (KPI)

| 指标类别 | 指标名称 | 目标值 | 通过标准 |
|----------|----------|--------|----------|
| **功能正确性** | 学术概念留存率 | 100% | ≥95% |
| | 研究连续性评分 | 5/5 | ≥4.5/5 |
| | Skill执行记录准确率 | 100% | ≥90% |
| | 反爬规避成功率 | 100% | =100%（仅使用开放学术资源） |
| **性能** | 知识检索延迟 | <300ms | <300ms |
| | 跨Agent同步延迟 | <300ms | <300ms |
| | arXiv API响应时间 | <3000ms | <3000ms |
| | GitHub抓取响应时间 | <5000ms | <5000ms |
| **可靠性** | 重复解释次数 | 0 | =0 |
| | 跨天记忆一致性 | 100% | =100% |
| | Skill执行日志完整性 | 100% | =100% |
| **效率** | Token节省率 | 减少68%+ | ≥68% |

### 3.2 缺陷分级标准

| 级别 | 定义 | 示例 | 处理策略 |
|------|------|------|----------|
| **P0-严重** | 学术资源访问失败 | arXiv API返回空结果、GitHub 403错误 | 立即阻断，检查网络/代理配置 |
| **P0-严重** | 跨天记忆丢失 | Day2要求重新定义研究背景 | 立即阻断，必须修复 |
| **P0-严重** | 实时同步延迟>300ms | Step 4.2延迟500ms | 阻断发布，限期修复 |
| **P1-高** | 概念重复解释 | Day2重新解释"向量数据库是什么" | 阻断发布，限期修复 |
| **P1-高** | Skill日志缺失 | web-fetch执行后未记录日志 | 阻断发布，限期修复 |
| **P2-中** | 论文检索延迟高 | arXiv响应5000ms但结果正确 | 记录，优化性能 |
| **P3-低** | 审计报告格式问题 | 缺少skill执行时间戳 | 记录，不影响发布 |

---