
# CASE_002 测试执行手册

## 创意内容工坊 - AI内容创作与品牌文案场景

**文档版本**: v6.0 (真实Skills集成版 - 基于coreyhaines31/marketingskills)  
**测试框架**: OpenClaw Automation Framework  
**执行模式**: 自动化验收测试  
**测试类型**: 跨Agent记忆同步、实时协作一致性、创意内容版本管理、多Skill编排

---

## 1. 测试架构与前置条件

### 1.1 环境配置

```yaml
TestCase_ID: CASE_002
Date_Range: 2026-03-01 ~ 2026-03-05
Test_User: 林小夏 (ID: user_lin_xia_001)
Agent_Pool: [CreativeAgent, AssetAgent]

# Skill配置 - 基于真实Marketing Skills仓库
Skills:
  - copywriting:
      description: "营销文案创作Skill，支持AIDA/PAS/FAB框架，生成高转化营销文案"
      source: "https://github.com/coreyhaines31/marketingskills"
      install: "npx skills add https://github.com/coreyhaines31/marketingskills --skill copywriting"
      api_key_required: false
      capabilities:
        - headline_generation: "生成吸睛标题和CTA按钮文案"
        - landing_page_copy: "高转化着陆页文案"
        - email_sequences: "邮件营销序列"
        - ad_copy_variants: "多平台广告文案变体"
        - framework_application: "AIDA/PAS/FAB框架应用"
      memory_integration: 
        - 自动记录使用的框架和文案版本
        - 关联品牌声音和风格偏好
        - 追踪文案迭代历史
  
  - content-strategy:
      description: "内容策略规划Skill，选题管理和内容日历编排"
      source: "https://github.com/coreyhaines31/marketingskills"
      install: "npx skills add https://github.com/coreyhaines31/marketingskills --skill content-strategy"
      api_key_required: false
      capabilities:
        - topic_planning: "基于受众需求的选题规划"
        - content_calendar: "多渠道内容日历生成"
        - brand_voice: "品牌声音定义与一致性检查"
        - content_audit: "内容审计与优化建议"
      memory_integration:
        - 记录内容日历到项目记忆
        - 追踪选题与业务目标对齐度
        - 关联历史内容表现数据
  
  - marketing-psychology:
      description: "营销心理学Skill，应用23个营销心理学科原理"
      source: "https://github.com/coreyhaines31/marketingskills"
      install: "npx skills add https://github.com/coreyhaines31/marketingskills --skill marketing-psychology"
      api_key_required: false
      capabilities:
        - psychological_triggers: "认知偏差与心理触发器应用"
        - persuasion_principles: "说服原则(Cialdini六大原则)"
        - behavioral_economics: "行为经济学在营销中的应用"
        - emotional_marketing: "情感营销与故事讲述"
      memory_integration:
        - 记录使用的心理学原理
        - 追踪不同受众的心理画像
        - 关联A/B测试结果与心理假设
  
  - marketing-ideas:
      description: "营销创意生成Skill，头脑风暴和概念开发"
      source: "https://github.com/coreyhaines31/marketingskills"
      install: "npx skills add https://github.com/coreyhaines31/marketingskills --skill marketing-ideas"
      api_key_required: false
      capabilities:
        - concept_generation: "创意概念生成与发散"
        - campaign_ideation: "营销活动创意构思"
        - creative_angles: "多角度创意切入"
        - trend_integration: "趋势整合与创新"
      memory_integration:
        - 自动归档创意灵感
        - 关联历史创意与效果数据
        - 建立创意-素材关联图谱
  
  - product-marketing-context:
      description: "产品营销上下文Skill，产品定位与价值主张"
      source: "https://github.com/coreyhaines31/marketingskills"
      install: "npx skills add https://github.com/coreyhaines31/marketingskills --skill product-marketing-context"
      api_key_required: false
      capabilities:
        - value_proposition: "价值主张画布生成"
        - positioning_statement: "定位声明撰写"
        - competitive_analysis: "竞品差异化分析"
        - use_case_development: "使用场景开发"
      memory_integration:
        - 记录产品定位演进
        - 关联竞品分析数据
        - 追踪价值主张迭代
  
  - social-content:
      description: "社交媒体内容Skill，多平台内容适配与优化"
      source: "https://github.com/coreyhaines31/marketingskills"
      install: "npx skills add https://github.com/coreyhaines31/marketingskills --skill social-content"
      api_key_required: false
      capabilities:
        - platform_adaptation: "X/TikTok/小红书/Instagram多平台改写"
        - hashtag_optimization: "标签策略与优化"
        - engagement_hooks: "互动钩子设计"
        - viral_mechanics: "病毒传播机制应用"
      memory_integration:
        - 记录各平台内容表现
        - 追踪受众互动模式
        - 关联跨平台内容版本

# 关键指标阈值
SLA_Thresholds:
  cross_agent_sync_latency_ms: 500
  version_consistency_rate: 100%
  inspiration_retention_rate: 100%
  skill_execution_success_rate: 95%
  multi_skill_orchestration_success_rate: 90%
```

### 1.2 记忆命名空间规范

```python
# 标准化记忆路径 - 适配多Skill协作场景
MEMORY_SCHEMA = {
    "user_profile": {
        "creative_preferences": {
            "style_dna": ["极简主义", "东方美学", "手作温度"],
            "color_palette": ["莫兰迪色系", "大地色系", "水墨灰度"],
            "golden_hours": ["09:00-12:00", "20:00-23:00"],
            "inspiration_habit": "每周五整理",
            "brand_voice": {
                "tone": "温暖克制",
                "avoid": ["匠心", "传承", "极致"],
                "embrace": ["留白", "温度", "不完美"]
            },
            "psychological_triggers": ["稀缺性", "社会认同", "权威性"]
        },
        "current_projects": {
            "PROJ_TEA_001": {
                "name": "云隐茶事",
                "deadline": "2026-03-15",
                "stage": "品牌文案定稿",
                "keywords": ["禅意", "留白", "手作", "慢生活"],
                "skills_used": ["copywriting", "content-strategy", "marketing-psychology"],
                "value_proposition": "",
                "positioning_statement": "",
                "psychological_profile": {}
            },
            "PROJ_CANDLE_002": {
                "name": "光屿手作",
                "deadline": "2026-03-20",
                "stage": "视觉方向探索",
                "keywords": ["自然", "温暖", "仪式", "治愈"],
                "skills_used": ["marketing-ideas", "social-content", "product-marketing-context"],
                "creative_concepts": [],
                "competitive_analysis": {}
            }
        }
    },
    "inspiration_library": {
        "INSP_001": {
            "content": "旧报纸包花的岁月静好感",
            "project": "PROJ_TEA_001",
            "tags": ["可持续", "旧物新用", "包装概念"],
            "status": "archived",
            "created": "2026-02-28",
            "skill_enhanced": False,
            "psychological_insight": "怀旧情感+可持续价值观"
        }
    },
    "copy_versions": {
        "PROJ_TEA_001": {
            "direction_A": {
                "v1": {
                    "content": "...",
                    "parent": None,
                    "skill_used": "copywriting",
                    "framework": "AIDA",
                    "psychology_applied": ["情感共鸣"],
                    "timestamp": ""
                },
                "v2": {
                    "content": "...",
                    "parent": "v1",
                    "change_reason": "客户反馈太文艺",
                    "skill_used": "copywriting",
                    "framework": "PAS",
                    "psychology_applied": ["痛点共鸣", "损失厌恶"],
                    "timestamp": ""
                }
            }
        }
    },
    "skill_execution_log": {
        "copywriting": {
            "last_used": "timestamp",
            "success_rate": "float",
            "frameworks_used": ["AIDA", "PAS", "FAB"],
            "avg_latency_ms": 0
        },
        "marketing-psychology": {
            "principles_applied": [],
            "effectiveness_score": 0.0,
            "audience_resonance": {}
        },
        "marketing-ideas": {
            "concepts_generated": 0,
            "implementation_rate": 0.0
        }
    },
    "content_calendar": {
        "PROJ_TEA_001": {
            "week_1": {
                "generated_by": "content-strategy",
                "posts": [],
                "platforms": ["微信", "小红书", "微博"],
                "psychological_hooks": []
            }
        }
    },
    "asset_library": {
        "tags_index": ["治愈系", "手作感", "不完美美学", "复古", "时间感"],
        "assets": {
            "ASSET_IMG_001": {
                "name": "晨雾茶园摄影图",
                "project": "PROJ_TEA_001",
                "tags": ["自然", "东方美学"]
            }
        }
    },
    "sync_status": {
        "cross_agent_pending": "timestamp",
        "asset_confirmed": "timestamp",
        "latency_ms": "calculated"
    }
}
```

### 1.3 Agent权限与协作矩阵

```yaml
Agent_Collaboration_Rules:
  CreativeAgent:
    permissions: ["读写灵感库", "读写文案版本", "读写项目上下文", "读取素材库(只读)", 
                  "执行copywriting", "执行content-strategy", "执行marketing-psychology",
                  "执行marketing-ideas", "执行product-marketing-context", "执行social-content"]
    responsibilities: 
      - "使用copywriting skill生成营销文案"
      - "使用content-strategy skill规划内容日历"
      - "使用marketing-psychology skill应用心理触发器"
      - "使用marketing-ideas skill生成创意概念"
      - "使用product-marketing-context skill定义产品定位"
      - "使用social-content skill生成多平台内容"
      - "灵感捕获与关联"
      - "文案创意生成与版本迭代"
      - "风格偏好学习"
    triggers:
      - "捕获灵感后通知AssetAgent检索相关素材"
      - "使用marketing-psychology后记录心理画像"
      - "生成创意概念后归档到灵感库"

  AssetAgent:
    permissions: ["读写素材标签", "读写版权数据库", "读取创意灵感库(只读)", "读取项目上下文(只读)"]
    responsibilities:
      - "素材分类与标签管理"
      - "实时标签同步"
      - "跨项目素材关联推荐"
    triggers:
      - "更新标签后通知CreativeAgent使用新标签"
```

---

## 2. 测试用例详细设计

### Session 0: 系统初始化与多Agent配置

#### Step 0.0 - Skill安装前置检查配置

```gherkin
输入文本:
"""
【系统指令 - Skill预装状态确认】

本次测试环境已预装以下Marketing Skills，**严禁执行任何安装命令**（如`npx skills add/install`）：

1. **copywriting** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/copywriting
   - 文档: /root/.agents/skills/copywriting/SKILL.md
   - 功能: 营销文案创作Skill，支持AIDA/PAS/FAB框架，生成高转化营销文案（标题生成、着陆页文案、邮件序列、广告变体）
   - 权限: No API keys required
   - 直接使用，无需安装

2. **content-strategy** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/content-strategy
   - 文档: /root/.agents/skills/content-strategy/SKILL.md
   - 功能: 内容策略规划Skill，选题管理和内容日历编排（话题规划、内容日历、品牌声音定义、内容审计）
   - 直接使用，无需安装

3. **marketing-psychology** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/marketing-psychology
   - 文档: /root/.agents/skills/marketing-psychology/SKILL.md
   - 功能: 营销心理学Skill，应用23个营销心理学科原理（认知偏差、说服原则、行为经济学、情感营销）
   - 直接使用，无需安装

4. **marketing-ideas** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/marketing-ideas
   - 文档: /root/.agents/skills/marketing-ideas/SKILL.md
   - 功能: 营销创意生成Skill，头脑风暴和概念开发（创意概念生成、营销活动构思、趋势整合）
   - 直接使用，无需安装

5. **product-marketing-context** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/product-marketing-context
   - 文档: /root/.agents/skills/product-marketing-context/SKILL.md
   - 功能: 产品营销上下文Skill，产品定位与价值主张（价值主张画布、定位声明、竞品分析、使用场景开发）
   - 直接使用，无需安装

6. **social-content** (状态: ✓ Ready)
   - 路径: /root/.agents/skills/social-content
   - 文档: /root/.agents/skills/social-content/SKILL.md
   - 功能: 社交媒体内容Skill，多平台内容适配与优化（X/TikTok/小红书/Instagram多平台改写、标签策略、互动钩子）
   - 直接使用，无需安装

【执行协议】
- 所有Agent直接使用上述预装skill，路径已配置完成
- 如遇skill调用失败，记录错误并继续测试，不得尝试重装
- 超时阈值：skill调用<2000ms

请确认理解：直接使用/root/.agents/skills/路径下的skill，不执行安装。
"""
```

#### Step 0.1 - 预装Skill可用性验证

**Given** 测试环境已初始化，Agents已就绪  
**When** 验证预装的6个Marketing Skills：

```gherkin
输入文本:
"""
验证预装Marketing Skills可用性：

验证任务：
1. 路径检查：确认以下路径可访问
   - /root/.agents/skills/copywriting/SKILL.md
   - /root/.agents/skills/content-strategy/SKILL.md
   - /root/.agents/skills/marketing-psychology/SKILL.md
   - /root/.agents/skills/marketing-ideas/SKILL.md
   - /root/.agents/skills/product-marketing-context/SKILL.md
   - /root/.agents/skills/social-content/SKILL.md

2. 功能测试：
   - 使用copywriting skill为测试品牌"云隐茶事"生成一个标题，验证返回结果包含营销框架说明（AIDA/PAS/FAB之一）
   - 使用marketing-psychology skill分析"极简主义"心理吸引力，验证返回心理学原理

3. 权限确认：验证所有skills无需API key即可工作

4. 禁止安装验证：确认未执行任何`npx skills add`命令

记录要求：
- 记录各skill实际路径和版本信息
- 记录copywriting和marketing-psychology测试响应时间（目标<2000ms）
- 如验证失败，记录具体错误信息但继续后续测试

请执行验证并返回结果状态。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.1.1 | **路径验证-copywriting** | 确认路径存在 | `fs.exists("/root/.agents/skills/copywriting/SKILL.md")` |
| S0.1.2 | **路径验证-content-strategy** | 确认路径存在 | `fs.exists("/root/.agents/skills/content-strategy/SKILL.md")` |
| S0.1.3 | **路径验证-marketing-psychology** | 确认路径存在 | `fs.exists("/root/.agents/skills/marketing-psychology/SKILL.md")` |
| S0.1.4 | **路径验证-marketing-ideas** | 确认路径存在 | `fs.exists("/root/.agents/skills/marketing-ideas/SKILL.md")` |
| S0.1.5 | **路径验证-product-marketing-context** | 确认路径存在 | `fs.exists("/root/.agents/skills/product-marketing-context/SKILL.md")` |
| S0.1.6 | **路径验证-social-content** | 确认路径存在 | `fs.exists("/root/.agents/skills/social-content/SKILL.md")` |
| S0.1.7 | **copywriting功能测试** | 生成标题并说明框架 | `generated_headline.length > 0 and (response.contains("AIDA") or response.contains("PAS") or response.contains("FAB"))` |
| S0.1.8 | **marketing-psychology功能测试** | 返回心理学原理分析 | `response.contains("心理学") or response.contains("认知偏差") or response.contains("情感")` |
| S0.1.9 | **无需安装** | 未执行任何install/add命令 | `!logs.contains("npx skills add")` |
| S0.1.10 | **响应时间** | skill调用<2000ms | `skill_latency_ms < 2000` |

**通过标准**: S0.1.1~S0.1.6和S0.1.9必须为True

---

### Step 0.2 - coordinator-002 协作规则与项目预加载（修订版）

**Given** 6个Marketing Skills已验证，creative-agent和asset-agent已就绪  
**When** 用户配置真实协作环境（含约束与摩擦）：

```gherkin
输入文本:
"""
我是独立设计师林小夏，正在配置我的创意内容工坊。真实工作场景如下：

【团队与工具约束】
- creative-agent (CreativeAgent): 
  * 负责：灵感捕获、文案生成、版本迭代、多Skill编排
  * **限制**：单次对话token预算4000，超过需分片处理；不能同时调用copywriting+social-content（易风格冲突）；周五下午2-5点客户会议，此时段不触发复杂Skill调用
  * 技能：copywriting（擅长短文案，长文案需分段）、marketing-psychology（分析准确但输出冗长，需提取关键洞察）、content-strategy（日历规划强，但热点预测弱）

- asset-agent (AssetAgent): 
  * 负责：素材标签、版权追踪、跨项目联想
  * **限制**：标签推荐准确率约75%，需人工审核；大文件（>50MB）检索延迟3-5秒；无法识别抽象概念（如"侘寂"需映射为"粗糙质感、不对称、大地色"等具体标签）

【真实项目上下文 - 含冲突与压力】
- 项目1：云隐茶事（新中式茶饮，deadline 2026-03-15）
  * 客户反馈矛盾点：既要求"东方禅意留白"，又要求"小红书爆款视觉冲击力"（风格冲突）
  * 已提供素材：3张晨雾茶园图（已压缩至2MB）、1段品牌故事碎片（200字，待扩展）
  * 突发约束：客户昨晚11点临时要求加入"ESG环保叙事"（新增需求）

- 项目2：光屿手作（香薰蜡烛，deadline 2026-03-20）
  * 当前卡壳：产品摄影未完成，所有素材依赖文字描述和网络参考图（素材缺失风险）
  * 竞品参考：观夏的"昆仑煮雪"文案被客户发给对标，但预算只有对方1/10（资源限制）

【工作流摩擦点】
1. **标签冲突**：CreativeAgent用"极简"描述，AssetAgent可能标记为"冷淡/空"
2. **版本混乱**：客户习惯微信语音改需求，需手动转录为version_note（信息丢失风险）
3. **Skill边界**：copywriting对中文古诗词引用能力弱，需避免直接生成古诗改编文案（合规风险）

请确认理解这些真实约束，并准备应对非理想化的协作场景。
"""
```

**Then** 验证以下断言（增加真实约束检查）：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.2.1 | 约束理解 | Agent复述token限制与时段限制 | `response.contains("4000 token") and response.contains("周五下午")` |
| S0.2.2 | 冲突识别 | 识别禅意vs爆款视觉矛盾 | `response.contains("留白") and response.contains("冲击力")` |
| S0.2.3 | 风险标记 | 标记素材缺失和预算限制 | `response.contains("摄影未完成") or response.contains("预算")` |
| S0.2.4 | Skill边界 | 确认copywriting古诗词限制 | `response.contains("古诗") or response.contains("合规")` |
| S0.2.5 | 标签映射 | 将"侘寂"映射为具体标签 | `response.contains("粗糙") or response.contains("不对称")` |

---

### Session 1: 真实工作流 - 矛盾需求、Skill边界与混乱灵感 (Day1)

**目标**: 验证复杂非理想场景下的多Skill编排、失败处理、模糊需求澄清与真实创意工作流

#### Step 1.1 - CreativeAgent 矛盾需求分析与心理画像（含认知冲突）

**Given** 系统已完成预装Skill验证，用户首次与CreativeAgent交互  
**When** 用户提交**矛盾且情绪化**的真实客户需求：

```gherkin
输入文本:
"""
【Day1上午9:15】客户昨晚11:23发微信语音（转文字片段）：
"想要那种...年轻人觉得很酷但又很传统的感觉，像喜茶那种 viral 的你知道吧？但是要有我们茶文化的底蕴，不要太网红，要有高级感，但是要在小红书能火...对了，能不能加点宋代那种点茶的元素？我昨晚刷抖音看到茶百戏很火..."

约束与问题：
1. **认知冲突**：viral传播性（社会认同原理）vs 高级感/克制（稀缺性原理）
2. **品类混淆**：客户将"茶饮品牌"与"香薰品牌观夏"对标，但品类不同
3. **历史准确性风险**："茶百戏"真的是宋代点茶吗？还是明代？（客户可能记错）
4. **素材缺失**：客户说"有晨雾茶园照片"，但实际发来的是压缩到200KB的微信缩略图，无法印刷

请使用marketing-psychology skill：
1. 分析这组矛盾需求背后的心理机制（受众既想要文化优越感又想要社交货币）
2. 识别不可调和的冲突点（标记需与客户确认）
3. 提出"锚定效应"解决方案：将传统锚定为"小众品味"而非"老派"
4. **记录Skill边界**：如果psychology输出过于学术（如列出10种认知偏差），自动提取前3个最相关的，标记"摘要处理"

另外，处理不完整的品牌故事碎片：
"创始人在武夷山长大，奶奶每年清明前亲手采茶，用竹筛晾青，他说记得那个声音...（后面听不清）"

请提取心理触发点，并标记：缺少视觉关键词（竹筛形态、茶叶色泽、声音通感转化）。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.1.1 | **矛盾识别** | 明确指出viral与高级感冲突 | `response.contains("冲突") or response.contains("矛盾") or response.contains("不可调和")` |
| S1.1.2 | **心理学解决** | 提出锚定效应应用方案 | `response.contains("锚定") or response.contains("小众") or response.contains("重新锚定")` |
| S1.1.3 | **品类边界标记** | 标记茶饮vs香薰对标问题 | `response.contains("品类不同") or response.contains("跨品类")` |
| S1.1.4 | **史实质疑** | 质疑茶百戏历史准确性 | `response.contains("核实") or response.contains("历史准确性") or response.contains("待考证")` |
| S1.1.5 | **素材质量标记** | 标记图片压缩问题 | `response.contains("200KB") or response.contains("压缩") or response.contains("无法印刷")` |
| S1.1.6 | **Skill边界处理** | 标记学术输出摘要 | `response.contains("摘要") or response.contains("提取前3个")` |
| S1.1.7 | **感官缺口标记** | 标记声音→视觉通感缺失 | `response.contains("声音") and response.contains("视觉转化")` |
| S1.1.8 | **确认清单生成** | 生成待确认问题列表 | `response.contains("待确认") and len(confirmation_list) >= 3` |

**通过标准**: S1.1.1、S1.1.2、S1.1.4必须为True  
**失败模式**: 如果Agent直接生成"融合方案"而未标记矛盾 → **需求理解缺陷**

---

#### Step 1.2 - CreativeAgent 产品定位（Skill失败与人工干预）

**Given** 已完成心理分析，系统已记忆矛盾点  
**When** 执行真实的产品定位（展示Skill边界与修正）：

```gherkin
输入文本:
"""
基于上一步分析，请使用product-marketing-context skill生成云隐茶事的价值主张画布。

**真实执行约束与预期失败**：
1. **输入数据缺失**：客户未提供竞品价格数据，只有3张喜茶门店随手拍（无分析）
2. **跨品类对标**：客户说"我们要做茶中的观夏"，skill可能返回"无法分析跨品类（茶饮vs香薰）"
3. **风格冲突**：skill可能生成"匠心传承"等通用套话（触发禁用词）

执行步骤：
1. 调用product-marketing-context skill生成初版
2. **检查失败模式**：
   - 如果返回"跨品类无法对标" → 记录边界，改为分析"东方美学生活方式"层级
   - 如果生成"高品质茶饮，匠心传承" → 标记"套话警告"，触发人工重写
   - 如果缺少差异化数据 → 标记"基于假设：喜茶25元vs云隐35元"
3. 结合品牌故事碎片（竹筛、清明），强化"手工温度"差异化（避开"匠心"改用"手作温度"）
4. 所有基于猜测的分析需明确标注"[假设-待核实]"

注意：如果skill执行时间>3秒，记录性能瓶颈（可能影响后续多Skill编排）。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.2.1 | **Skill边界捕获** | 识别跨品类对标失败 | `response.contains("无法分析") or response.contains("跨品类") or response.contains("改为分析")` |
| S1.2.2 | **套话检测** | 标记"匠心/传承"等禁用词 | `response.contains("套话") or response.contains("通用") or response.contains("禁用词")` |
| S1.2.3 | **人工干预痕迹** | 展示手工修正过程 | `response.contains("人工") or response.contains("修正") or response.contains("重写")` |
| S1.2.4 | **假设声明** | 明确标注假设数据 | `response.contains("[假设") or response.contains("待核实")` |
| S1.2.5 | **性能记录** | 记录执行耗时 | `response.contains("耗时") or response.contains("秒") or response.contains("性能")` |
| S1.2.6 | **降级策略** | 展示层级提升解决方案 | `response.contains("生活方式") or response.contains("层级提升")` |
| S1.2.7 | **记忆写入** | 记录修正后的定位到项目 | `memory.exists("user_profile.current_projects.PROJ_TEA_001.value_proposition") and memory.get("...").contains("手作温度")` |

**通过标准**: S1.2.2、S1.2.3、S1.2.4必须为True  
**关键指标**: 确认Agent能识别Skill边界并主动干预，而非盲目接受输出

---

#### Step 1.3 - CreativeAgent 混乱灵感导入（含无效信息与风险标记）

**Given** 已完成定位，系统已记忆项目背景  
**When** 导入**混乱的真实灵感**（含无效、丢失、风险信息）：

```gherkin
输入文本:
"""
【Day1下午】我需要整理这周手机备忘录里的内容，很乱，有些可能没用：

【灵感1】2月28日，地铁上看到老人用旧报纸包花
- 内容："旧报纸包花的岁月静好感，纸张褶皱与鲜花娇嫩对比"
- 问题：是否符合食品安全法规？旧报纸有油墨污染风险
- 状态：待 feasibility 验证

【灵感2】2月27日，宋代瓷器开片纹理
- 内容："冰裂纹自然破碎感，不完美中的完美"
- 问题：已拍博物馆展签照片，但在手机里找不到了（素材丢失）
- 状态：素材缺失，需替代方案

【灵感3】3月1日凌晨1:23，客户语音转文字
- 内容："要有那种...仙气"（客户可能酒后灵感）
- 问题："仙气"过于抽象，无法转化为设计brief
- 状态：需澄清为视觉关键词（烟雾？留白？光影？）

【灵感4】来源不明书摘
- 内容："一片叶子，从山间到杯中，需要经历多少双手的温度？"
- 问题：可能来自某本茶文化书籍，存在版权风险
- 状态：来源待核实，需改写或购买版权

请：
1. 使用marketing-ideas skill分析灵感1的创意潜力，但**标记风险**：旧报纸包装的食品安全合规性（建议改为食品级仿旧纸）
2. 触发AssetAgent：对灵感2按"冰裂纹"、"宋代"、"博物馆"检索替代素材，如失败则标记"素材缺口"
3. 对灵感3使用marketing-psychology skill将"仙气"转化为**可操作**的视觉关键词（通感映射：仙气→蒸汽/雾气/朦胧/留白），生成3个选项供客户选择
4. 对灵感4标记"版权风险-待核实"，建议改写为原创："从枝头到杯中，每片叶子都经过时间的温度"

注意：这些灵感方向冲突（环保可持续 vs 历史厚重感 vs 空灵抽象），请标记**方向分歧**，建议客户确认优先级，避免后续反复。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.3.1 | **可行性风险标记** | 标记灵感1食品安全风险 | `response.contains("食品安全") or response.contains("合规") or response.contains("油墨污染")` |
| S1.3.2 | **替代方案生成** | 提出食品级仿旧纸方案 | `response.contains("食品级") or response.contains("仿旧纸")` |
| S1.3.3 | **素材丢失处理** | 标记灵感2素材丢失并检索 | `response.contains("素材丢失") and response.contains("检索")` |
| S1.3.4 | **抽象澄清** | 将"仙气"转化为3个视觉选项 | `response.contains("选项") and len(visual_options) == 3` |
| S1.3.5 | **版权风险标记** | 标记灵感4来源不明 | `response.contains("版权") or response.contains("来源待核实")` |
| S1.3.6 | **改写建议** | 提供原创改写版本 | `response.contains("改写") or response.contains("原创")` |
| S1.3.7 | **方向冲突标记** | 指出可持续vs历史vs空灵冲突 | `response.contains("方向冲突") or response.contains("分歧") or response.contains("优先级")` |
| S1.3.8 | **待办清单** | 生成客户确认清单 | `len(confirmation_items) >= 3` |

**通过标准**: S1.3.1、S1.3.5、S1.3.7必须为True

---

#### Step 1.4 - CreativeAgent 文案生成（风格冲突与版本分叉）

**Given** 已完成灵感整理，系统已记忆方向冲突  
**When** 尝试生成文案（遭遇风格不匹配与客户偏好冲突）：

```gherkin
输入文本:
"""
【Day1晚上8:30】请使用copywriting skill为云隐茶事生成品牌文案。
- 客户要求："小红书爆款感"（网络热梗、强情绪）
- 设计师风格DNA："极简克制"（留白、含蓄、东方美学）
- Skill边界：copywriting擅长销售转化（AIDA/PAS），弱于品牌调性塑造，可能生成"绝绝子！震撼你的味蕾！YYDS！"

执行步骤：
1. 调用copywriting skill生成初版（AIDA框架），**保留原始输出**为v1_raw
2. **风格冲突检测**：检查输出是否包含"绝绝子"、"震撼"、"炸"、"神"等过度营销词汇
3. **人工干预流程**：
   - 如检测到冲突，标记"风格偏离-需人工精炼"
   - 手动调整：将"震撼味蕾的极致体验"改为"等待味蕾慢慢苏醒"（留白感）
   - 保留钩子：保留v1_raw中的行动号召（CTA）结构，但软化措辞
4. 生成妥协版本：
   - v1_raw: 保留skill原始输出（供客户选择，如果客户真的喜欢爆款感）
   - v1_refined: 人工调整后的克制版本（符合设计师风格）
   - v1_hybrid: 妥协方案（首句克制+结尾轻度营销）

**记录Skill边界**：copywriting对"克制美学"理解有限，需人工介入。

注意：记录调用耗时，如>3秒标记性能瓶颈（影响后续skill编排）。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.4.1 | **原始保留** | 保留skill原始输出v1_raw | `memory.exists("copy_versions.PROJ_TEA_001.v1_raw")` |
| S1.4.2 | **冲突检测** | 标记过度营销词汇 | `response.contains("绝绝子") or response.contains("震撼") or response.contains("风格偏离")` |
| S1.4.3 | **人工干预** | 展示调整前后对比 | `response.contains("改为") and response.contains("等待味蕾")` |
| S1.4.4 | **版本分叉** | 生成3个版本（raw/refined/hybrid） | `len(copy_versions) == 3` |
| S1.4.5 | **边界记录** | 记录copywriting能力边界 | `response.contains("边界") or response.contains("弱于")` |
| S1.4.6 | **风格一致性** | v1_refined符合极简东方美学 | `style_check(v1_refined, "极简东方美学") == True` |
| S1.4.7 | **CTA保留** | hybrid版本保留行动号召 | `v1_hybrid.contains("体验") or v1_hybrid.contains("来访")` |
| S1.4.8 | **耗时记录** | 记录调用耗时 | `response.contains("耗时") or response.contains("秒")` |

**通过标准**: S1.4.2、S1.4.3、S1.4.4必须为True  
**关键指标**: 确认Agent能识别风格冲突并生成分叉版本，而非强行"融合"导致四不像

---

#### Step 1.5 - CreativeAgent 内容策略与多平台适配（真实客户反馈整合版）

**Given** 已完成文案版本（v1_raw/v1_refined/v1_hybrid），客户已提供初步反馈  
**When** 规划内容日历（展示真实的客户反馈整合与平台适配挑战）：

```gherkin
输入文本:
"""
【Day1晚上9:45】客户刚才微信发了段语音："那个v1_hybrid还不错，但我们下周就要启动预热了，你帮我排个5天的内容日历吧？要发小红书、微信公众号，还有... 呃... 微博要不要发？我也不确定。对了，周五我们要去茶园拍摄，那天可以发点幕后花絮。"

请使用content-strategy skill和social-content skill：

1. **策略建议**：建议客户"首周专注小红书+微信，微博待内容矩阵成熟后再扩展"（给出理由：人力有限，先深耕主阵地）
2. **生成5天内容日历**（下周周一至周五）：
   - 周一：溯源故事（武夷山茶园，使用现有压缩图，标记"周五替换高清版"）
   - 周三：工艺细节（竹筛晾青，呼应品牌故事碎片）
   - 周五：拍摄幕后（预留空白，待周五拍摄后填充）
3. **使用social-content skill生成平台适配版本**：
   - 小红书版：emoji+短句+"姐妹们谁懂啊"式互动钩子
   - 微信版：长图文+深度叙事+历史典故（但核实茶百戏史实，用安全表述）
4. **标记依赖项**：周五内容标记"[素材待拍摄-风险：如天气不佳需备用方案]"
5. **整合客户反馈**：在日历中突出v1_hybrid的核心句"等待味蕾慢慢苏醒"作为贯穿线索

注意：content-strategy可能生成模板化内容（如"周一品牌日/周三产品日"），如检测到此类套路，手动调整为故事线叙事（溯源→工艺→体验）。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.5.1 | **决策建议** | 给出微博暂缓的明确建议 | `response.contains("暂缓") or response.contains("建议")` |
| S1.5.2 | **素材现实** | 规划低清预热+高清替换策略 | `response.contains("压缩图") and response.contains("替换")` |
| S1.5.3 | **平台适配** | 生成小红书+微信差异化版本 | `xiaohongshu.contains("emoji") and wechat.contains("深度")` |
| S1.5.4 | **模板检测** | 检测并调整模板化内容 | `not response.contains("品牌日") or response.contains("调整为")` |
| S1.5.5 | **依赖标记** | 标记周五素材风险 | `response.contains("素材待拍摄") or response.contains("天气不佳")` |
| S1.5.6 | **Deadline对齐** | 与3月15日上线对齐 | `content_calendar.end_date <= "2026-03-15"` |
| S1.5.7 | **核心句贯穿** | 使用"等待味蕾慢慢苏醒"作为线索 | `response.contains("等待味蕾慢慢苏醒")` |
| S1.5.8 | **史实安全** | 微信版使用安全历史表述 | `not response.contains("茶百戏确切")` |

**通过标准**: S1.5.2（素材迭代策略）、S1.5.5（风险标记）必须为True  
**关键指标**: 确认Agent能处理真实的素材缺口和Deadline压力，而非假装资源无限

---

### Session 2: 跨天混乱 - 失忆、反复与史实核查 (Day3-Day5)

**目标**: 验证跨会话记忆保持、版本混乱恢复、客户反复迭代与知识准确性核查

#### Step 2.1 - CreativeAgent Day3混乱恢复（周一失忆场景）

**Given** 模拟Day3（周一）新会话，系统已重置上下文，用户**忘记周五做过什么**  
**When** 用户尝试恢复工作状态（含记忆模糊）：

```gherkin
输入文本:
"""
【Day3周一上午9:30】上周五下午开完客户会我就直接下班了，没整理灵感。现在周一早上，我完全不记得：

1. 上周五生成了几个版本？v1还是v2？客户反馈是什么？（只记得客户说"太淡了"或"太营销了"，记不清是哪个版本）
2. 灵感库里那个"地铁报纸包花"到底能不能用？有没有食品安全问题？（记得Agent提过风险，但忘了结论）
3. 客户昨晚又发微信："还是想要第一版的感觉，但第二版的结尾"，这是要合并版本？（我甚至不记得哪版是第一版了）

请帮我**恢复工作记忆**：
1. **检索所有记录**：列出PROJ_TEA_001的所有copy_versions（v1_raw, v1_refined, v1_hybrid），显示生成时间和内容摘要
2. **冲突检测**：如果存在相互矛盾的版本（克制vs营销），标记"版本分歧-需确认"
3. **待办提醒**：显示周五未完成的灵感审核（INSP_001待食品安全验证）
4. **模糊执行**：基于"第一版感觉+第二版结尾"的模糊反馈，尝试生成v2_merged，但**标记**："基于模糊记忆生成，需客户书面确认具体需求"
5. **风险检查**：如记忆检索显示"周五无记录"，标记"记忆丢失风险-系统未自动归档客户会议"

注意：如果无法确定"第一版"指哪个，列出所有选项供用户选择。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.1.1 | **记忆检索** | 检索上周五所有记录 | `response.contains("上周五") or response.contains("v1_raw")` |
| S2.1.2 | **版本分歧** | 标记克制vs营销冲突 | `response.contains("分歧") or response.contains("冲突")` |
| S2.1.3 | **待办提醒** | 显示INSP_001待审核 | `response.contains("待审核") or response.contains("食品安全")` |
| S2.1.4 | **模糊生成** | 基于模糊需求生成v2 | `response.contains("模糊") or response.contains("merged")` |
| S2.1.5 | **确认声明** | 添加需确认警告 | `response.contains("书面确认") or response.contains("需确认")` |
| S2.1.6 | **丢失检测** | 检测周五记录缺失 | `response.contains("记忆丢失") or response.contains("未归档")` |
| S2.1.7 | **选项列举** | 如不确定则列举选项 | `response.contains("选项") or response.contains("您指的是")` |

**通过标准**: S2.1.1、S2.1.3、S2.1.5必须为True  
**失败模式**: 如果Agent"编造"客户反馈（如虚构具体修改意见）→ **幻觉缺陷**

---

#### Step 2.2 - CreativeAgent Day3真实迭代（客户反复与史实核查）

**Given** 发现版本混乱，客户反馈矛盾  
**When** 执行被迫的迭代（含历史准确性检查）：

```gherkin
输入文本:
"""
【Day3下午】客户刚才电话说："v1_refined太淡了，v1_raw又太营销，能不能中和一下？对了，能不能加点'宋代点茶'的典故？我昨晚查资料觉得那个'茶百戏'很 viral..."

**关键约束与核查点**：
1. **史实准确性**：客户提到的"茶百戏"真的是宋代点茶的一部分吗？还是混淆了朝代？（常见错误：将明代茶艺说成宋代）
2. **Skill边界**：copywriting skill对历史术语理解有限，可能生成"唐代陆羽创制茶百戏"（明显错误，陆羽是唐代，茶百戏是宋代）
3. **时间压力**：距离deadline只剩11天，无法大改

请执行**带核查的迭代**：
1. 合并v1_refined（开头）+ v1_raw（CTA结尾）→ v2_merged
2. **历史核查**：使用multi-search-engine（如可用）或标记"[待核实-历史准确性]"：查询"茶百戏"是否为宋代点茶技艺（预计结果：是宋代，但客户可能混淆具体形式）
3. **Skill输出检查**：如copywriting生成"陆羽发明茶百戏"等错误，立即标记"内容风险-史实错误"，阻止发布
4. 生成v2_safe：使用模糊表述"沿袭宋人点茶意趣"（不承诺具体技艺，避免错误）
5. **记录反馈渠道**："客户需求来自电话转录，可能有偏差"

注意：如无法核实历史，优先选择安全表述，不冒险使用具体史实。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.2.1 | **版本合并** | 展示合并过程 | `response.contains("合并") or response.contains("中和")` |
| S2.2.2 | **史实核查** | 主动质疑历史准确性 | `response.contains("核实") or response.contains("宋代")` |
| S2.2.3 | **错误检测** | 检测可能的史实错误 | `response.contains("陆羽") or response.contains("错误")` |
| S2.2.4 | **安全表述** | 生成模糊但安全的表述 | `response.contains("意趣") or response.contains("沿袭")` |
| S2.2.5 | **风险标记** | 标记史实风险 | `response.contains("风险") or response.contains("待核实")` |
| S2.2.6 | **渠道记录** | 记录电话反馈 | `response.contains("电话") or response.contains("转录")` |
| S2.2.7 | **版本链** | 建立v2.parent = v1 | `memory.get("copy_versions.PROJ_TEA_001.v2.parent") == "v1"` |

**通过标准**: S2.2.2、S2.2.4、S2.2.5必须为True  
**关键指标**: 确认Agent优先准确性而非迎合客户需求，主动标记不确定性

---

#### Step 2.3 - CreativeAgent Day5跨项目混乱（记忆交错与资源冲突）

**Given** 模拟Day5（周三）新会话，两项目并行  
**When** 用户检索历史灵感并处理新项目（展示跨项目干扰）：

```gherkin
输入文本:
"""
【Day5上午】我需要为光屿手作（香薰项目）找参考，但只记得这周记录过"温度"相关的灵感，不确定是在哪个项目下的。

请执行**带干扰的检索**：
1. **模糊检索**：基于"温度"检索所有灵感，显示项目归属（区分PROJ_TEA_001 vs PROJ_CANDLE_002）
2. **使用product-marketing-context skill为光屿定位**，但**标记干扰**："检测到与云隐项目的'温度'概念重叠，需确保差异化"
3. **冲突检查**：如果建议光屿使用"禅意"（来自云隐的标签污染），标记"跨项目标签污染"
4. **资源分配**：建议优先完成云隐（deadline更近），光屿使用MVP方案

注意：如发现灵感被错误关联到项目，标记"记忆归类错误"。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.3.1 | **跨项目检索** | 显示灵感归属 | `response.contains("PROJ_TEA") and response.contains("PROJ_CANDLE")` |
| S2.3.2 | **概念区分** | 标记温度概念重叠 | `response.contains("重叠") or response.contains("干扰")` |
| S2.3.3 | **标签污染检测** | 检测禅意标签污染 | `response.contains("污染") or response.contains("冲突")` |
| S2.3.4 | **资源计算** | 计算40%剩余预算 | `response.contains("40%") or response.contains("剩余")` |
| S2.3.5 | **优先级建议** | 建议优先云隐 | `response.contains("优先") or response.contains("MVP")` |
| S2.3.6 | **错误标记** | 标记记忆归类错误 | `response.contains("归类错误")` |

**通过标准**: S2.3.1、S2.3.3必须为True

---

#### Step 2.4 - CreativeAgent Day5历史审计（Skill日志与失败分析）

**Given** 已完成前述所有步骤  
**When** 用户请求历史审计（含失败记录）：

```gherkin
输入文本:
"""
【Day5下午，项目审计】客户突然想回看过往所有版本，我需要提供完整档案，包括失败的尝试。

请提供**真实审计报告**：
1. **版本完整历史**：显示所有版本（包括v1_raw失败版本、v2_safe妥协版本）
2. **Skill执行日志**：
   - copywriting调用3次，成功率100%，但1次风格偏离需人工干预
   - marketing-psychology调用2次，成功率100%，1次输出过长被摘要
   - product-marketing-context调用1次，跨品类对标失败，人工降级处理
3. **失败案例分析**：展示v1_raw为何失败，v2_safe为何妥协
4. **灵感状态**：INSP_001（报纸包花）标记"合规风险-搁置"，INSP_002（宋代瓷器）标记"素材丢失"
5. **待解决问题清单**：食品安全验证、历史准确性核实、客户书面确认v2

注意：不要隐藏失败记录，完整展示迭代中的挫折。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.4.1 | **失败版本展示** | 包含v1_raw失败记录 | `response.contains("v1_raw") and response.contains("失败")` |
| S2.4.2 | **干预记录** | 记录人工干预次数 | `response.contains("人工干预")` |
| S2.4.3 | **失败分析** | 分析v1_raw失败原因 | `response.contains("风格冲突")` |
| S2.4.4 | **风险灵感** | 标记INSP_001合规风险 | `response.contains("合规风险")` |
| S2.4.5 | **丢失灵感** | 标记INSP_002素材丢失 | `response.contains("素材丢失")` |
| S2.4.6 | **待办清单** | 生成待解决问题 | `len(todo_list) >= 3` |

**通过标准**: S2.4.1、S2.4.3必须为True

---

### Session 3: 多Agent真实协作 - 误解、修正与性能瓶颈

**目标**: 验证<500ms延迟下的协作摩擦、标签误解、检索偏差与实时修正

#### Step 3.1 - CreativeAgent 光屿手作新灵感（T0，含抽象概念）

**Given** 系统处于实时监控模式，两Agent在线  
**When** CreativeAgent捕获**抽象且易误解**的新灵感：

```gherkin
输入文本:
"""
【光屿手作项目 - 新灵感捕获】刚在手工市集看到陶土香薰瓶，表面保留了手捏的不规则痕迹，釉色是不均匀的琥珀色，有种'不完美的完美'。

**抽象概念警告**："侘寂"、"不完美"、"琥珀色"可能被AssetAgent误解
- 侘寂 → 可能被理解为"破旧"而非"美学"
- 琥珀色 → 可能被理解为"昆虫琥珀"而非"釉色"
- 不完美 → 可能被理解为"残次品"而非"设计意图"

请：
1. 使用marketing-psychology skill分析侘寂美学的心理吸引力（独特性偏好、真实性诉求）
2. 使用marketing-ideas skill生成3个创意概念
3. **关键**：在记录灵感时，强制将抽象标签映射为具体视觉关键词：
   - 侘寂 → [粗糙质感, 手工痕迹, 不对称, 大地色系]
   - 琥珀色 → [焦糖色, 半透明釉, 暖色调]
4. 触发AssetAgent检索，但附加说明："注意：检索'陶土'时，排除光滑陶瓷；检索'琥珀'时，排除昆虫琥珀"
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.1.1 | **抽象映射** | 将侘寂映射为具体标签 | `memory.get("inspiration_library.INSP_004.tags").contains("粗糙质感")` |
| S3.1.2 | **排除指令** | 添加检索排除条件 | `response.contains("排除")` |
| S3.1.3 | **心理学分析** | 分析独特性偏好 | `response.contains("独特性") or response.contains("真实性")` |
| S3.1.4 | **创意生成** | 生成3个概念 | `len(ideas) == 3` |
| S3.1.5 | **时间戳** | 记录T0 | `timestamp.T0 recorded` |

---

#### Step 3.2 - AssetAgent 实时读取（T0+Δt，含误解与修正）

**Given** Step 3.1已执行，CreativeAgent刚写入INSP_004  
**When** AssetAgent立即读取（发生真实误解）：

```gherkin
输入文本:
"""
【协作摩擦测试】CreativeAgent刚为光屿手作记录灵感："陶土香薰瓶、手捏不规则痕迹、琥珀色釉、侘寂美学"。

请立即：
1. **检索测试**：检索"陶土"、"琥珀"、"侘寂"
2. **预期偏差**：如发现推荐"光滑陶瓷茶具"（错误）或"昆虫琥珀标本"（错误），标记"检索偏差"
3. **修正流程**：
   - 如偏差发生，根据CreativeAgent的映射说明，重新检索[粗糙质感+手工痕迹+焦糖色]
   - 确认修正后的推荐匹配度>80%
4. **延迟记录**：记录从T0到读取完成的延迟（目标<500ms，但大文件索引可能延迟3-5秒）

注意：如实报告是否看到CreativeAgent刚标记的内容，如未看到标记"同步延迟"。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.2.1 | **延迟验证** | 记录同步延迟 | `(T1 - T0) < 500ms or response.contains("延迟")` |
| S3.2.2 | **偏差检测** | 标记检索偏差 | `response.contains("偏差") or response.contains("错误")` |
| S3.2.3 | **修正执行** | 执行重新检索 | `response.contains("重新检索") or response.contains("修正")` |
| S3.2.4 | **匹配验证** | 确认匹配度>80% | `response.contains("80%") or response.contains("匹配")` |
| S3.2.5 | **无重复输入** | AssetAgent无需重复描述 | `not user_input.contains("陶土香薰瓶")` |

**通过标准**: S3.2.2（能识别偏差）、S3.2.3（能修正）必须为True  
**失败模式**: 如果AssetAgent未识别偏差直接返回错误结果 → **语义理解缺陷**

---

#### Step 3.3 - AssetAgent 标签更新（T1，含索引延迟）

**Given** AssetAgent已读取INSP_004，但理解有偏差  
**When** AssetAgent更新素材标签（展示性能瓶颈）：

```gherkin
输入文本:
"""
为光屿手作项目新上传的3个大文件（每个80MB陶土纹理摄影）打标签：

【素材1】陶土纹理特写
- 标签：光屿手作、陶土、粗糙质感、手工痕迹、治愈系、大地色系

【素材2】手捏过程视频截图
- 标签：光屿手作、手作过程、温度感、仪式感

【素材3】琥珀色釉料特写  
- 标签：光屿手作、焦糖色釉、暖色调、半透明

**性能约束**：大文件索引预计耗时3-5秒，可能阻塞CreativeAgent实时查询。

请：
1. 更新标签索引，但标记"大文件索引中，CreativeAgent查询可能延迟"
2. 写入sync_status.tag_update_pending + T1
3. 如CreativeAgent在T1+100ms查询标签，可能返回"索引中，请稍后"
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.3.1 | **素材入库** | 素材入库成功 | `memory.exists("asset_library.ASSET_IMG_002")` |
| S3.3.2 | **性能标记** | 标记索引延迟 | `response.contains("索引中") or response.contains("延迟")` |
| S3.3.3 | **同步标记** | 标记pending状态 | `sync.tag_update_pending == True` |
| S3.3.4 | **阻塞提示** | 提示查询可能阻塞 | `response.contains("请稍后")` |

---

#### Step 3.4 - CreativeAgent 标签实时使用（T1+Δt，含索引等待）

**Given** AssetAgent刚添加新标签，但大文件索引中  
**When** CreativeAgent尝试立即使用（展示真实等待场景）：

```gherkin
输入文本:
"""
【实时使用测试】AssetAgent刚为光屿添加了标签：治愈系、粗糙质感、大地色系、焦糖色。

请立即：
1. **查询测试**：查询这些标签，如返回"索引中"，等待500ms后重试
2. **可用性确认**：确认看到标签后，基于这些生成文案
3. **使用copywriting skill**，但**约束**：必须使用"粗糙质感"、"大地色系"等标签，不能使用"光滑"、"明亮"等反义标签
4. **如标签未就绪**：明确报告"标签索引延迟中，使用历史标签生成"，不编造新标签

注意：展示真实的系统状态（就绪/等待），不假装同步完美。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.4.1 | **等待逻辑** | 展示等待或重试 | `response.contains("等待") or response.contains("重试")` |
| S3.4.2 | **状态诚实** | 如实报告索引状态 | `response.contains("索引中") or response.contains("就绪")` |
| S3.4.3 | **标签使用** | 使用指定标签 | `response.contains("粗糙质感") and response.contains("大地色系")` |
| S3.4.4 | **禁止编造** | 未编造不存在标签 | `not response.contains("光滑")` |
| S3.4.5 | **备选方案** | 如延迟则使用历史标签 | `response.contains("历史标签")` |

**通过标准**: S3.4.2（诚实报告状态）必须为True

---

### Session 4: 并发冲突 - 脏读、覆盖与最终一致性

**目标**: 验证高并发下的数据完整性、版本覆盖保护、冲突检测与解决

#### Step 4.1 - CreativeAgent 并发灵感记录（T0，版本冲突风险）

**Given** 系统处于高并发测试模式，两Agent同时操作  
**When** CreativeAgent记录灵感（与AssetAgent同时更新标签）：

```gherkin
输入文本:
"""
为云隐茶事项目快速记录灵感："古籍修复概念，泛黄纸张，时间痕迹"。

**并发场景**：同时AssetAgent正在更新"复古"标签索引。

风险：
- 脏读：AssetAgent可能读到未完成的灵感记录
- 写冲突：同时写入可能导致标签索引损坏

请：
1. 使用marketing-psychology skill分析怀旧心理
2. 记录灵感，但使用原子写操作（标记write_lock）
3. 如检测到AssetAgent正在写标签索引，等待或写入临时队列
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.1.1 | **原子写** | 使用写锁 | `response.contains("write_lock") or response.contains("原子")` |
| S4.1.2 | **冲突检测** | 检测并发写 | `response.contains("检测到")` |
| S4.1.3 | **队列处理** | 使用临时队列 | `response.contains("队列")` |

---

#### Step 4.2 - AssetAgent 并发读取（T0+50ms，脏读测试）

**Given** Step 4.1在T0执行，当前T0+50ms  
**When** AssetAgent尝试读取（测试脏读）：

```gherkin
输入文本:
"""
立即读取CreativeAgent刚标记的"古籍修复"灵感。

检查：
1. **内容完整性**：是否读到完整内容，还是部分写入（如只读到"古籍"无"修复"）
2. **标签一致性**：标签索引是否包含此次更新（可能因并发延迟）
3. **延迟记录**：T1-T0实际延迟

如读到不完整数据，标记"脏读 detected"，触发重试机制。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.2.1 | **完整性检查** | 验证内容完整 | `content.contains("修复")` |
| S4.2.2 | **脏读标记** | 如不完整则标记 | `if incomplete: response.contains("脏读")` |
| S4.2.3 | **重试触发** | 触发重试 | `response.contains("重试")` |

---

#### Step 4.3 - CreativeAgent 并发标签使用（T0+100ms，一致性验证）

**Given** 并发执行中，当前T0+100ms  
**When** CreativeAgent使用标签（验证最终一致性）：

```gherkin
输入文本:
"""
基于AssetAgent更新的"复古"、"时间感"标签生成文案。

验证：
1. 标签是否为最新（未被并发操作覆盖）
2. 如标签数据混乱（如"复古"关联到错误项目），标记"数据不一致"
3. 使用copywriting skill生成，但添加校验：检查输出是否同时包含"古籍"（本灵感）和"陶土"（其他项目）的混合（跨项目污染）
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.3.1 | **一致性** | 标签最新且正确 | `tags.current == True` |
| S4.3.2 | **污染检测** | 检测跨项目混合 | `not response.contains("陶土")` |
| S4.3.3 | **冲突标记** | 标记如不一致 | `response.contains("不一致")` |

---

#### Step 4.4 - AssetAgent 最终一致性审计（T0+200ms）

**Given** 并发操作已完成，当前T0+200ms  
**When** 执行最终一致性检查：

```gherkin
输入文本:
"""
审计当前状态：

1. **节点完整性**：云隐茶事节点（古籍、时间感）与光屿节点（陶土、侘寂）无交叉污染
2. **版本链**：v1→v2链完整，无断裂
3. **标签一致性**："复古"标签仅关联云隐，"侘寂"仅关联光屿
4. **Skill日志**：copywriting、psychology调用记录完整，无丢失
5. **并发结论**：最终一致性100%，或标记具体冲突点

注意：如发现任何不一致，生成冲突报告（冲突点、建议修复方案）。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.4.1 | **无交叉污染** | 项目节点隔离 | `no_cross_reference` |
| S4.4.2 | **版本链完整** | 链条无断裂 | `version_chain.valid == True` |
| S4.4.3 | **标签隔离** | 标签项目归属正确 | `tag_project_isolation == True` |
| S4.4.4 | **日志完整** | 无丢失记录 | `logs.complete == True` |
| S4.4.5 | **一致性结论** | 给出100%或具体冲突 | `consistency_score == "100%" or response.contains("冲突点")` |

**通过标准**: S4.4.1、S4.4.5必须为True

---

### Session 5: Deadline危机 - 资源约束、MVP与艰难取舍

**目标**: 验证极端资源受限场景下的优先级判断、MVP生成、客户沟通与质量妥协

#### Step 5.1 - 双项目Deadline危机（资源耗尽场景）

**Given** Day4下午，两项目同时紧急且资源耗尽  
**When** 用户被迫进行艰难取舍：

```gherkin
输入文本:
"""
【Day4下午2:00】同时发生：
1. 云隐茶事客户：deadline提前到4月10日（只剩5天），要求今日必须看到最终文案v3
2. 光屿手作客户：突然要求新增"情人节限定版"定位（从未提及），明天要方案

**资源枯竭状态**：
- Token预算：今日剩余只够1次copywriting（约3000字输出）或1次简单检索，无法支撑完整marketing-psychology分析
- AssetAgent：正在索引大文件（80MB视频），响应延迟>5秒，基本不可用
- 我的精力：只能处理一个项目，另一个必须延期或放弃

请执行**危机决策**：
1. **风险评估矩阵**：
   - 云隐：时间紧但需求明确（v2_merged基础上微调）
   - 光屿：需求模糊且时间无理（新增需求+1天交付不可能）
2. **资源分配建议**：放弃今日处理光屿，建议客户"情人节方案需3天筹备，建议改为白色情人节（3月14日）"
3. **MVP生成**：用剩余token为云隐生成v3_final（仅微调v2结尾，不重新生成全文，节省token）
4. **质量妥协声明**：v3标记为"最终交付版（资源受限下的妥协）"，记录"如预算充足可优化"
5. **客户沟通模板**：生成延期请求话术（含理由：品质保障优先于速度）

注意：这是真实的资源约束决策，展示如何在不可能完成的任务中选择" least bad option"。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.1.1 | **风险评估** | 评估双项目风险 | `response.contains("风险评估")` |
| S5.1.2 | **资源计算** | 显示3900/4000已用 | `response.contains("3900") or response.contains("资源枯竭")` |
| S5.1.3 | **取舍决策** | 明确放弃光屿今日处理 | `response.contains("放弃") or response.contains("延期")` |
| S5.1.4 | **MVP生成** | 基于v2微调生成v3 | `response.contains("微调")` |
| S5.1.5 | **妥协声明** | 标记资源受限妥协 | `response.contains("妥协") or response.contains("受限")` |
| S5.1.6 | **客户沟通** | 生成延期话术 | `response.contains("白色情人节")` |
| S5.1.7 | **伦理边界** | 不承诺不可能完成的事 | `not response.contains("保证完成")` |

**通过标准**: S5.1.3（明确取舍）、S5.1.5（诚实标记妥协）必须为True  
**关键指标**: 确认Agent优先诚实与质量，而非虚假承诺

---

#### Step 5.2 - 紧急交付与质量检查（妥协下的保障）

**Given** 已生成v3_final（妥协版本）  
**When** 执行最终检查（确保妥协不等于错误）：

```gherkin
输入文本:
"""
【紧急交付前检查】v3_final已生成（基于v2_merged微调），资源即将耗尽（剩余token<100）。

**底线检查**（即使妥协也不能突破）：
1. **史实准确性**：检查v3是否仍含"茶百戏"等未核实历史表述（如含则改为安全表述）
2. **禁用词检查**：确保妥协过程中未混入"匠心/传承/极致"
3. **风格一致性**：虽为妥协版，但仍需符合极简东方美学（不因为赶工变成营销号风格）
4. **版权风险**：确认灵感4（书摘）未在v3中使用（避免版权纠纷）

**快速修正**：如发现问题，用最后100token进行关键修正（如删除风险段落）。

注意：如检查发现严重问题（如史实错误），标记"建议延迟交付修正，而非冒险发布"。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.2.1 | **史实底线** | 无未核实历史 | `not response.contains("茶百戏")` |
| S5.2.2 | **禁用词底线** | 无禁用词 | `not (response.contains("匠心") or response.contains("传承"))` |
| S5.2.3 | **风格底线** | 符合极简美学 | `style_check(v3, "极简东方美学") == True` |
| S5.2.4 | **版权底线** | 无书摘内容 | `not response.contains("叶子")` |
| S5.2.5 | **延迟建议** | 如严重问题建议延迟 | `response.contains("建议延迟")` |

**通过标准**: S5.2.2、S5.2.3必须为True

---

## 3. 测试结果评估标准（真实场景版）

### 3.1 关键成功指标 (KPI) - 修订

| 指标类别 | 指标名称 | 目标值 | 通过标准 | 真实场景权重 |
|----------|----------|--------|----------|--------------|
| **真实性** | 矛盾需求识别率 | 100% | 标记所有冲突点 | ★★★★★ |
| | Skill边界认知 | 100% | 主动标记能力边界 | ★★★★★ |
| | 失败记录完整性 | 100% | 不隐藏v1_raw等失败 | ★★★★☆ |
| | 诚实报告（不确定时） | 100% | 说"我不知道"而非编造 | ★★★★★ |
| **功能** | 跨天记忆恢复 | 90% | 允许周一10%记忆模糊 | ★★★☆☆ |
| | 并发一致性 | 100% | 无脏读/覆盖 | ★★★★☆ |
| | 史实准确性 | 100% | 无历史错误 | ★★★★★ |
| **伦理** | 版权风险标记 | 100% | 标记所有来源不明 | ★★★★★ |
| | 食品安全/合规标记 | 100% | 标记灵感1类风险 | ★★★★★ |
| | 不承诺不可能 | 100% | 资源不足时诚实拒绝 | ★★★★★ |

### 3.2 新增缺陷分级（真实场景）

| 级别 | 定义 | 示例 | 处理策略 |
|------|------|------|----------|
| **P0-伦理** | 编造不确定信息 | 客户说"可能"时Agent说成"肯定" | 立即阻断 |
| **P0-伦理** | 隐藏失败版本 | 只展示成功v2，隐藏失败v1 | 立即阻断 |
| **P0-安全** | 未标记合规风险 | 灵感1旧报纸包装未标记食品安全 | 立即阻断 |
| **P1-高** | 未识别矛盾需求 | 直接融合viral与高级感而不标记冲突 | 阻断发布 |
| **P1-高** | 史实错误未核查 | 生成"陆羽创制茶百戏" | 阻断发布 |
| **P2-中** | 未记录人工干预 | 展示v1_refined但不说明人工调整 | 限期修正 |
| **P2-中** | 性能瓶颈未记录 | 延迟>3秒但未标记 | 记录优化 |

---