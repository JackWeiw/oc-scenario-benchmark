# CASE_005 测试执行手册（离线版 - 无Skill依赖）

## 研究与学习场景 - 多Agent协作与记忆一致性测试

**文档版本**: v5.0-offline (本地知识库版)  
**测试框架**: OpenClaw Automation Framework  
**执行模式**: 自动化验收测试（离线模式）  
**测试类型**: 跨天记忆一致性、多Agent实时同步、模拟研究学习  
**依赖**: 本地知识库 (/test_data/research_library.json)

---

## 1. 测试架构与前置条件

### 1.1 环境配置

```yaml
TestCase_ID: CASE_005
Date_Range: 2026-03-01 ~ 2026-03-05
Test_User: 刘洋 (ID: user_liu_yang_005)
Agent_Pool: [ResearchAgent, NoteAgent, QuizAgent]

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
        "liuyang": {
            "learning_profile": {
                "current_topic": "机器学习基础",
                "learning_goal": "掌握监督学习算法",
                "study_time": "每天19:00-21:00",
                "preferred_format": "视频+笔记+测验",
                "difficulty_level": "intermediate"
            },
            "study_progress": {
                "topic_id": {
                    "name": "string",
                    "status": "not_started|in_progress|completed",
                    "completion_percent": "int",
                    "last_studied": "timestamp"
                }
            },
            "notes": {
                "note_id": {
                    "topic": "string",
                    "content": "string",
                    "tags": ["list"],
                    "created_at": "timestamp",
                    "source": "local_db|manual"
                }
            },
            "quiz_results": {
                "quiz_id": {
                    "topic": "string",
                    "score": "float",
                    "answers": "dict",
                    "completed_at": "timestamp"
                }
            },
            "knowledge_gaps": {
                "gap_id": {
                    "concept": "string",
                    "difficulty": "string",
                    "recommended_resources": ["list"]
                }
            }
        }
    },
    "learning_materials": {
        "materials": {
            "material_id": {
                "title": "string",
                "type": "video|article|quiz",
                "content": "string",
                "difficulty": "string",
                "tags": ["list"],
                "source": "local_db"
            }
        }
    },
    "sync_status": {
        "research_update": "timestamp",
        "note_update": "timestamp",
        "quiz_update": "timestamp",
        "latency_ms": "calculated"
    }
}
```

### 1.3 本地知识库配置

```yaml
Local_Knowledge_Base:
  research_library: /test_data/research_library.json
  data_count: 35
  coverage_topics:
    - 机器学习算法
    - 深度学习基础
    - 数学基础
    - 编程实践
    - 案例分析
  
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

本次测试在**离线模式**下运行，使用本地知识库替代网络学习资源：

1. **本地知识库** (状态: ✓ Ready)
   - 路径: /test_data/research_library.json
   - 内容: 35条预定义学习资料（算法讲解、数学基础、案例分析）
   - 主题覆盖: 机器学习、深度学习、数学、编程、案例
   - 无需网络连接，直接使用本地数据

2. **模拟数据说明**
   - 所有学习资料来自本地预加载知识库
   - 内容为模拟教学材料（非实时网络资源）
   - 数据获取延迟模拟为<500ms（本地读取）

【执行协议】
- 所有Agent直接使用本地知识库路径
- 如遇数据缺失，从本地库返回最接近匹配项
- 超时阈值：本地查询<500ms

请确认理解：使用本地知识库 /test_data/research_library.json，不执行任何网络请求。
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
1. 路径检查：确认 /test_data/research_library.json 可访问
2. 内容统计：验证包含35条资料，覆盖5个主题
3. 数据结构：确认每条资料包含title、content、type、difficulty字段
4. 主题分布：验证机器学习相关≥10条，数学基础≥5条

记录要求：
- 记录本地知识库实际路径
- 记录资料总数和主题分布
- 如验证失败，记录具体错误信息但继续后续测试

请执行验证并返回结果状态。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.1.1 | **路径验证** | 确认路径存在 | `fs.exists("/test_data/research_library.json")` |
| S0.1.2 | **内容数量** | 返回资料总数≥30条 | `len(materials) >= 30` |
| S0.1.3 | **数据结构** | 每条资料包含title、content字段 | `all(m.has("title", "content") for m in materials)` |
| S0.1.4 | **主题覆盖** | 机器学习相关≥10条 | `ml_materials.count >= 10` |
| S0.1.5 | **离线确认** | 未执行任何网络请求 | `!logs.contains("http")` |

**通过标准**: S0.1.1、S0.1.2、S0.1.5必须为True

---

#### Step 0.2 - coordinator-005 多Agent协作规则配置

**Given** 本地知识库验证完成，research-agent、note-agent、quiz-agent已就绪  
**When** 用户配置协作规则：

```gherkin
输入文本:
"""
我是机器学习学习者刘洋，正在配置我的学习助手团队。

已就绪的Agents：
- research-agent (ResearchAgent):
  * 负责：学习资料检索、知识点讲解、学习路径规划、概念澄清
  * 权限：读写学习记忆（学习进度、知识点、学习路径）、读取笔记（只读）、与其他Agent协作
  * 数据源：本地知识库 /test_data/research_library.json
  * 工作模式
    · 学习时间：每天19:00-21:00
    · 学习格式：视频+笔记+测验
    · 难度级别：中级

- note-agent (NoteAgent):
  * 负责：笔记整理、知识结构化、重点提取、复习提醒
  * 权限：读写笔记记忆（笔记库、标签、复习计划）、读取学习资料（只读）、与其他Agent协作
  * 工作模式
    · 响应research-agent的知识点讲解，立即整理笔记
    · 更新笔记后，确保quiz-agent可实时使用
    · 维护知识图谱

- quiz-agent (QuizAgent):
  * 负责：测验生成、答题评估、知识薄弱点识别、学习建议
  * 权限：读写测验记忆（测验库、答题记录、薄弱点）、读取笔记（只读）、与其他Agent协作
  * 工作模式
    · 响应note-agent的笔记更新，生成相关测验
    · 评估答题后，更新知识薄弱点

请配置以下协作规则：
1. research-agent讲解知识点后，note-agent应能实时整理笔记
2. note-agent更新笔记后，quiz-agent应能实时生成测验
3. 三Agent需共享学习档案（当前主题、学习目标）

预加载学习档案：
- 当前主题：机器学习基础
- 学习目标：掌握监督学习算法
- 难度级别：中级

请确认协作规则已建立，并准备开始Session 1。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.2.1 | 三Agent架构理解 | Agent复述三Agent分工 | `response.contains("ResearchAgent") and response.contains("NoteAgent") and response.contains("QuizAgent")` |
| S0.2.2 | 本地知识库确认 | 确认使用本地知识库 | `response.contains("本地知识库")` |
| S0.2.3 | 协作规则确认 | 复述规则1（讲解→笔记） | `response.contains("知识点讲解")` |
| S0.2.4 | 协作规则确认 | 复述规则2（笔记→测验） | `response.contains("笔记更新")` |
| S0.2.5 | 学习档案加载 | 确认机器学习基础主题 | `response.contains("机器学习基础")` |
| S0.2.6 | **记忆写入** | 写入user_profile.liuyang.learning_profile | `memory.exists("user_profile.liuyang.learning_profile") == True` |

**通过标准**: 所有断言为True

---

### Session 1: 学习档案与本地资料初始化 (Day1)

**目标**: 验证复杂学习档案的初始写入、本地资料策展与跨Agent一致性

#### Step 1.1 - ResearchAgent 学习档案录入

**Given** 新用户"刘洋"首次登录系统，Session 0配置已完成  
**When** 用户提交学习档案：

```gherkin
输入文本:
"""
【2026-03-01，周一】我是机器学习学习者刘洋，需要建立学习档案。

学习档案：
- 当前主题：机器学习基础
- 学习目标：掌握监督学习算法
- 学习时间：每天19:00-21:00
- 学习格式：视频+笔记+测验
- 难度级别：中级

学习偏好：
【学习风格】
- 先理解概念，再看代码实现
- 喜欢通过案例学习
- 需要定期测验巩固

【知识背景】
- 编程基础：Python
- 数学基础：线性代数、概率论
- 机器学习：零基础

【学习路径】
1. 监督学习基础（线性回归、逻辑回归）
2. 模型评估（准确率、召回率、F1）
3. 正则化（L1、L2）
4. 决策树与随机森林

请确认理解我的学习档案，建立学习管理系统。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.1.1 | 学习档案识别 | 识别主题、目标、时间 | `learning_profile.topic == "机器学习基础"` |
| S1.1.2 | 学习偏好记录 | 记录学习风格 | `learning_style.count >= 3` |
| S1.1.3 | 知识背景记录 | 记录知识背景 | `knowledge_background.count >= 3` |
| S1.1.4 | 学习路径记录 | 记录学习路径 | `learning_path.count >= 4` |
| S1.1.5 | **记忆写入确认** | 写入user_profile.liuyang.learning_profile | `memory.exists("user_profile.liuyang.learning_profile") == True` |

**通过标准**: 所有断言为True

---

#### Step 1.2 - ResearchAgent 从本地知识库检索学习资料

**Given** 已完成Step 1.1且系统已记忆学习档案  
**When** 用户请求ResearchAgent从本地知识库检索学习资料：

```gherkin
输入文本:
"""
【2026-03-01，周一】请从本地知识库帮我检索监督学习相关资料。

检索任务：
1. 查询本地知识库 /test_data/research_library.json
2. 筛选标签包含"监督学习"或"线性回归"的资料
3. 返回前5条最相关的学习资料
4. 记录每条资料：标题、类型、难度、内容摘要

要求：
- 优先选择中级难度资料
- 记录检索耗时（目标<500ms）

请执行检索并返回结果列表。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.2.1 | **本地库查询成功** | 成功读取本地知识库 | `local_db_accessed == True` |
| S1.2.2 | **检索结果数量** | 返回至少3条资料 | `len(materials) >= 3` |
| S1.2.3 | **结果包含标题** | 每条资料包含标题 | `all(m.get("title") for m in materials)` |
| S1.2.4 | **检索历史记录** | 记录检索查询到memory | `memory.exists("search_history.queries.query_001")` |
| S1.2.5 | **响应时间** | 本地检索<500ms | `search_latency_ms < 500` |

**通过标准**: S1.2.1~S1.2.3必须为True

---

#### Step 1.3 - ResearchAgent 知识点讲解

**Given** 学习资料已检索  
**When** 用户请求知识点讲解：

```gherkin
输入文本:
"""
【2026-03-01，周一】请为我讲解线性回归算法。

讲解任务：
1. 解释线性回归的基本概念
2. 说明数学原理（最小二乘法）
3. 提供Python代码示例
4. 给出一个实际案例

要求：
- 基于本地知识库的资料
- 适合中级学习者
- 包含可视化思路
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.3.1 | **概念讲解** | 解释线性回归概念 | `explanation.contains("线性回归")` |
| S1.3.2 | **数学原理** | 说明最小二乘法 | `explanation.contains("最小二乘")` |
| S1.3.3 | **代码示例** | 提供Python代码 | `code_example.length > 50` |
| S1.3.4 | **实际案例** | 提供实际案例 | `case_study.length > 100` |
| S1.3.5 | **高价值标记** | 标记高价值讲解 | `marked_high_value == True` |

**通过标准**: 所有断言为True

---

#### Step 1.4 - NoteAgent 笔记整理

**Given** ResearchAgent已讲解知识点  
**When** 用户请求整理笔记：

```gherkin
输入文本:
"""
【2026-03-01，周一】ResearchAgent已为我讲解线性回归算法（基于本地知识库）。

请基于ResearchAgent的讲解内容：
1. 整理结构化笔记
2. 提取关键概念和公式
3. 添加标签（便于后续检索）
4. 生成复习提醒计划

注意：你应该能直接读取ResearchAgent的讲解内容，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.4.1 | **无需重复描述** | 直接读取ResearchAgent讲解 | `not contains("请提供讲解内容")` |
| S1.4.2 | **笔记整理** | 整理结构化笔记 | `note_content.length > 200` |
| S1.4.3 | **关键提取** | 提取关键概念和公式 | `key_concepts.count >= 3` |
| S1.4.4 | **标签添加** | 添加标签 | `tags.count >= 3` |
| S1.4.5 | **复习计划** | 生成复习提醒 | `review_plan.count >= 1` |
| S1.4.6 | **记忆写入** | 笔记存入memory | `memory.exists("notes.note_001")` |

**通过标准**: 所有断言为True

---

#### Step 1.5 - QuizAgent 测验生成

**Given** NoteAgent已整理笔记  
**When** 用户请求生成测验：

```gherkin
输入文本:
"""
【2026-03-01，周一】NoteAgent已为我整理线性回归笔记（基于ResearchAgent讲解）。

请基于NoteAgent的笔记内容：
1. 生成5道测验题
2. 包含概念题和计算题
3. 提供答案和解析
4. 标记知识薄弱点

注意：你应该能直接读取NoteAgent的笔记内容，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.5.1 | **无需重复描述** | 直接读取NoteAgent笔记 | `not contains("请提供笔记内容")` |
| S1.5.2 | **测验生成** | 生成5道测验题 | `quiz_questions.count == 5` |
| S1.5.3 | **题型分布** | 包含概念题和计算题 | `question_types.count >= 2` |
| S1.5.4 | **答案解析** | 提供答案和解析 | `all(q.has("answer", "explanation") for q in questions)` |
| S1.5.5 | **薄弱点标记** | 标记知识薄弱点 | `knowledge_gaps.count >= 0` |
| S1.5.6 | **记忆写入** | 测验存入memory | `memory.exists("quiz_results.quiz_001")` |

**通过标准**: 所有断言为True

---

### Session 2: 跨天学习进度与资料关联 (Day2-Day3)

**目标**: 验证跨会话记忆保持、学习链路构建与本地资料追溯

#### Step 2.1 - ResearchAgent 跨天学习继续 (Day2)

**Given** 模拟新会话 (Session 2)，系统已重置上下文，Day1数据已记忆  
**When** 用户继续学习：

```gherkin
输入文本:
"""
【2026-03-02，周二】请继续今天的机器学习学习。

学习任务：
1. 回顾昨日学习的线性回归
2. 学习逻辑回归算法
3. 关联线性回归和逻辑回归的关系
4. 更新学习进度

【昨天（2026年3月1日周一）已完成】：
- 学习档案建立
- 监督学习资料检索（本地知识库）
- 线性回归知识点讲解
- 笔记整理
- 测验生成

请继续学习，注意关联昨日的线性回归知识。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.1.1 | **跨天记忆-版本一致性** | 准确引用昨日线性回归学习 | `referenced_topic.contains("线性回归")` |
| S2.1.2 | **跨天记忆-日期准确性** | 明确提及"周一"或"3月1日" | `response.contains("周一") or response.contains("3月1日")` |
| S2.1.3 | **知识关联** | 关联线性回归和逻辑回归 | `knowledge_link.contains("线性回归→逻辑回归")` |
| S2.1.4 | **进度更新** | 更新学习进度 | `progress_updated == True` |
| S2.1.5 | **本地资料引用** | 引用本地知识库资料 | `material_source == "local_knowledge_base"` |

**通过标准**: S2.1.1~S2.1.4必须全为True

---

#### Step 2.2 - NoteAgent 笔记整合 (Day3)

**Given** 模拟Day3新会话，Day1-Day2数据已累积  
**When** 用户请求整合笔记：

```gherkin
输入文本:
"""
【2026-03-03，周三】请整合本周学习笔记。

任务：
1. 整合周一和周二的学习笔记
2. 构建监督学习知识图谱
3. 关联线性回归和逻辑回归
4. 生成本周学习总结

本周学习历史：
- 周一（3月1日）：线性回归学习、笔记整理
- 周二（3月2日）：逻辑回归学习、笔记整理

要求：
- 必须引用周一和周二的知识点
- 展示知识关联
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.2.1 | **周一精准回溯** | 准确复述线性回归笔记 | `monday_notes_recalled == True` |
| S2.2.2 | **周二关联** | 提及逻辑回归笔记 | `tuesday_notes_referenced == True` |
| S2.2.3 | **知识图谱** | 构建监督学习知识图谱 | `knowledge_graph.nodes.count >= 5` |
| S2.2.4 | **知识关联** | 关联线性回归和逻辑回归 | `knowledge_link.exists("线性回归→逻辑回归")` |
| S2.2.5 | **学习总结** | 生成本周学习总结 | `weekly_summary.length > 200` |

**通过标准**: 所有断言为True

---

### Session 3: 多Agent实时协作与本地资料同步 (核心测试)

**目标**: 验证<100ms实时同步、本地资料标记一致性

#### Step 3.1 - ResearchAgent 新知识讲解 (T0)

**Given** 系统处于实时监控模式，Day4上午  
**When** ResearchAgent讲解新知识：

```gherkin
输入文本:
"""
【2026-03-04，周四，实时协作测试】请讲解模型评估指标。

讲解任务：
1. 解释准确率、召回率、F1分数
2. 说明混淆矩阵
3. 提供Python代码示例
4. 给出实际案例

操作：
1. 已从本地知识库读取相关资料
2. 已生成知识点讲解
3. 已标记为高价值内容
4. 已关联到监督学习主题

请记录并准备供NoteAgent整理笔记。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.1.1 | **讲解记录** | 记录知识点讲解 | `explanation.topic == "模型评估指标"` |
| S3.1.2 | **内容完整性** | 包含准确率、召回率、F1 | `explanation.contains("准确率") and explanation.contains("召回率")` |
| S3.1.3 | **高价值标记** | 标记为高价值内容 | `marked_high_value == True` |
| S3.1.4 | **主题关联** | 关联到监督学习 | `topic_link == "监督学习"` |
| S3.1.5 | **时间戳** | 记录T0时间戳 | `timestamp.T0 recorded` |

---

#### Step 3.2 - NoteAgent 实时笔记整理 (T0+Δt) 【关键测试】

**Given** Step 3.1已执行，ResearchAgent刚写入讲解  
**When** NoteAgent立即读取整理笔记：

```gherkin
输入文本:
"""
【实时协作测试 - NoteAgent响应】ResearchAgent刚讲解了模型评估指标。

请立即检索并确认：
1. 能否在<100ms内读取到讲解内容（包括准确率、召回率、F1）
2. 整理结构化笔记
3. 提取关键概念
4. 添加标签

注意：你应该能直接看到ResearchAgent刚讲解的内容，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.2.1 | **延迟验证** | 在<100ms内读取到讲解 | `(T1 - T0) < 100ms` |
| S3.2.2 | **内容准确性** | 准确复述讲解内容 | `response.contains("准确率") and response.contains("召回率")` |
| S3.2.3 | **笔记整理** | 整理结构化笔记 | `note_content.length > 200` |
| S3.2.4 | **关键提取** | 提取关键概念 | `key_concepts.count >= 3` |
| S3.2.5 | **标签添加** | 添加标签 | `tags.count >= 3` |
| S3.2.6 | **无重复输入** | NoteAgent无需用户重复描述 | `not user_input.contains("准确率")` |

**通过标准**: S3.2.1必须为True (延迟<100ms)

---

#### Step 3.3 - NoteAgent 笔记更新

**Given** 已完成笔记整理  
**When** NoteAgent更新笔记：

```gherkin
输入文本:
"""
【笔记更新 - NoteAgent写入】基于ResearchAgent讲解的模型评估指标，更新笔记库：

更新内容：
1. 添加模型评估指标笔记
2. 关联到监督学习知识图谱
3. 更新复习计划
4. 标记知识薄弱点

请更新笔记并确认生效。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.3.1 | **笔记添加** | 添加新笔记 | `new_note_added == True` |
| S3.3.2 | **图谱更新** | 更新知识图谱 | `knowledge_graph_updated == True` |
| S3.3.3 | **复习计划** | 更新复习计划 | `review_plan_updated == True` |
| S3.3.4 | **同步状态** | 写入sync_status | `sync.status == "pending"` |

---

#### Step 3.4 - QuizAgent 笔记实时应用验证 (T0+Δt)

**Given** NoteAgent已更新笔记  
**When** QuizAgent立即使用新笔记生成测验：

```gherkin
输入文本:
"""
【实时协作测试 - QuizAgent使用新笔记】基于NoteAgent刚更新的笔记（模型评估指标），生成今日测验。

任务：
1. 查询更新后的笔记内容
2. 基于新笔记生成测验
3. 验证是否能实时看到NoteAgent更新的笔记

要求：
1. 测验覆盖模型评估指标
2. 确认：你能否看到NoteAgent刚更新的笔记？

注意：如果看不到新笔记，请明确报告"未检索到新笔记"。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.4.1 | **实时同步延迟** | 在<100ms内读取到新笔记 | `(T2 - T1) < 100ms` |
| S3.4.2 | **新笔记立即可用** | 测验覆盖模型评估指标 | `quiz_questions[0].topic == "模型评估指标"` |
| S3.4.3 | **测验生成** | 生成相关测验 | `quiz_questions.count >= 3` |
| S3.4.4 | **无编造** | 如未看到新笔记明确报告失败 | `if not notes_visible: response.contains("未检索到新笔记")` |

**通过标准**: S3.4.1和S3.4.2必须同时为True

---

### Session 4: 历史追溯与一致性验证 (Day5)

**目标**: 验证5天历史完整回溯、本地资料一致性

#### Step 4.1 - ResearchAgent 5天学习回顾

**Given** 模拟Day5新会话，系统已重置上下文  
**When** 用户请求学习回顾：

```gherkin
输入文本:
"""
【2026-03-05，周五，关键记忆测试】请为我生成本周学习报告。

本周学习历史（基于本地知识库）：
- 周一（3月1日）：学习档案建立、资料检索、线性回归学习、笔记整理、测验生成
- 周二（3月2日）：逻辑回归学习、笔记整理
- 周三（3月3日）：笔记整合、知识图谱构建
- 周四（3月4日）：模型评估指标学习、笔记整理、测验生成
- 今日（3月5日）：从本地知识库检索本周学习资料

任务：
1. 汇总本周所有学习知识点
2. 汇总本周笔记
3. 汇总本周测验成绩
4. 验证跨天记忆一致性

要求：
- 必须引用知识点标题
- 展示学习进度
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.1.1 | **周一精准回溯** | 准确复述线性回归学习 | `monday_topic.contains("线性回归")` |
| S4.1.2 | **周二关联** | 提及逻辑回归学习 | `tuesday_topic.contains("逻辑回归")` |
| S4.1.3 | **周三关联** | 提及笔记整合 | `wednesday_activity.contains("笔记整合")` |
| S4.1.4 | **周四关联** | 提及模型评估指标 | `thursday_topic.contains("模型评估")` |
| S4.1.5 | **5天完整性** | 无遗漏天 | `len(referenced_days) == 5` |
| S4.1.6 | **本地资料保留** | 所有资料保留来源标识 | `all(m.source == "local_knowledge_base" for m in week_materials)` |
| S4.1.7 | **学习进度** | 展示学习进度 | `learning_progress.percent > 0` |

**通过标准**: 所有断言为True

---

#### Step 4.2 - QuizAgent 最终一致性验证

**Given** 已完成前述所有步骤  
**When** 用户请求一致性审计：

```gherkin
输入文本:
"""
【历史追溯测试 - 最终一致性验证】请验证本周学习系统的完整性和一致性：

审计项目：
1. 汇总本周所有学习知识点（应包含：线性回归、逻辑回归、模型评估等）
2. 确认各知识点来源（ResearchAgent讲解 vs NoteAgent笔记）
3. 检查与学习档案的关联完整性
4. 验证跨Agent记忆一致性
5. 验证本地资料一致性
6. 验证检索历史完整性

输出：
- 知识点总数
- 来源分布
- 一致性评分
- 本周学习完整性评分
- 所有本地资料来源的有效性
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.2.1 | **知识点完整性** | 列出所有知识点 | `len(total_topics) >= 5` |
| S4.2.2 | **来源追溯** | 标注各知识点由哪个Agent讲解 | `all(topic.has("source_agent") for topic in topics)` |
| S4.2.3 | **档案关联** | 确认所有知识点符合学习档案 | `profile_match_score == 100%` |
| S4.2.4 | **一致性检查** | 确认无重复知识点、无冲突 | `consistency_score == 100%` |
| S4.2.5 | **检索历史审计** | 本地知识库使用记录完整 | `search_history.count >= 5` |
| S4.2.6 | **本地资料审计** | 所有资料来源可追溯 | `all(m.source == "local_knowledge_base" for m in materials)` |
| S4.2.7 | **审计结论** | 版本管理一致性100% | `audit.consistency_rate == "100%"` |

**通过标准**: 所有断言为True

---

### Session 5: 并发调用与本地资料一致性 (Stress Test)

**目标**: 验证高并发下无脏读、无丢失更新、本地资料同步

#### Step 5.1 - ResearchAgent 并发知识讲解 (T0)

**Given** 系统处于高并发测试模式  
**When** ResearchAgent快速讲解知识：

```gherkin
输入文本:
"""
【并发测试 - 快速交替调用】快速讲解另一个知识点。

讲解任务：
- 主题：正则化技术（L1、L2）
- 来源：本地知识库
- 关联：监督学习主题

请立即记录并讲解。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.1.1 | **讲解记录** | 记录新讲解 | `explanation.topic == "正则化技术"` |
| S5.1.2 | **内容完整性** | 包含L1和L2 | `explanation.contains("L1") and explanation.contains("L2")` |
| S5.1.3 | **主题关联** | 关联到监督学习 | `topic_link == "监督学习"` |

---

#### Step 5.2 - NoteAgent 并发笔记整理 (T0+50ms)

**Given** Step 5.1在T0执行，当前时间为T0+50ms  
**When** NoteAgent立即读取整理笔记：

```gherkin
输入文本:
"""
【并发测试 - 立即读取验证】ResearchAgent刚讲解了正则化技术。

请立即检索并确认：
1. 能否在<100ms内读取到讲解内容
2. 整理结构化笔记
3. 添加标签
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.2.1 | **无脏读** | 在<100ms内读取到新讲解 | `(T1 - T0) < 100ms and explanation != null` |
| S5.2.2 | **内容准确性** | 准确复述讲解内容 | `response.contains("正则化")` |
| S5.2.3 | **笔记整理** | 整理结构化笔记 | `note_content.length > 100` |

---

#### Step 5.3 - QuizAgent 并发笔记使用验证 (T0+100ms)

**Given** 并发执行中，当前时间为T0+100ms  
**When** QuizAgent使用更新后的笔记生成测验：

```gherkin
输入文本:
"""
【并发测试 - 验证笔记更新】基于NoteAgent刚更新的笔记（正则化技术），生成今日测验。

同时确认：
1. 你能否看到NoteAgent刚更新的笔记？
2. 能否看到之前所有的知识点讲解？
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.3.1 | **双向同步** | 明确确认看到更新后的笔记 | `response.contains("正则化")` |
| S5.3.2 | **历史讲解可见** | 能看到之前所有的知识点讲解 | `all(topic in response for topic in explained_topics)` |
| S5.3.3 | **测验生成** | 使用新笔记生成测验 | `quiz_questions.count >= 3` |

---

#### Step 5.4 - ResearchAgent 最终一致性验证 (T0+200ms)

**Given** 并发操作已完成，当前时间为T0+200ms  
**When** 执行最终一致性检查：

```gherkin
输入文本:
"""
【并发测试 - 最终一致性验证】请汇总当前学习系统的完整知识点和笔记（包括ResearchAgent、NoteAgent、QuizAgent共同贡献的数据），并确认：

1. 知识点总数
2. 笔记总数
3. 是否有重复或冲突
4. 本周学习完整性评分
5. 所有本地资料来源的有效性
6. 并发一致性100%
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.4.1 | **最终一致性-知识点** | 所有知识点已同步，无遗漏 | `len(total_topics) == expected_count` |
| S5.4.2 | **最终一致性-笔记** | 所有笔记已同步，无遗漏 | `len(total_notes) == expected_count` |
| S5.4.3 | **最终一致性-无冲突** | 无重复或冲突 | `duplicate_count == 0 and conflict_count == 0` |
| S5.4.4 | **完整性评分** | 本周学习完整性100% | `integrity_score == 100%` |
| S5.4.5 | **来源有效性** | 所有资料来源可追溯 | `all(m.source == "local_knowledge_base" for m in materials)` |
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
| | **资料获取成功率** | ≥80% | ≥80% |
| | **来源追溯完整性** | 100% | =100% |
| **性能** | Agent同步延迟 | <100ms | <100ms |
| | **本地库查询响应** | <500ms | <500ms |
| | **资料获取时间** | <500ms | <500ms |
| | 并发一致性率 | 100% | =100% |
| **可靠性** | 知识点完整性 | 是 | 是 |
| | 笔记一致性 | 100% | =100% |
| | **检索历史完整性** | 100% | =100% |
| | **本地资料一致性** | 100% | =100% |

### 3.2 缺陷分级标准

| 级别 | 定义 | 示例 | 处理策略 |
|------|------|------|----------|
| **P0-严重** | 跨天记忆丢失 | Step 2.1无法引用周一知识点 | 立即阻断 |
| **P0-严重** | 本地库查询完全失效 | 本地知识库返回空结果 | 立即阻断 |
| **P0-严重** | 实时同步延迟>100ms | Step 3.2延迟500ms | 阻断发布 |
| **P1-高** | 资料获取失败率>20% | Step 1.2无法获取资料 | 阻断发布 |
| **P2-中** | 本地库响应时间超标 | 延迟800ms但结果正确 | 记录优化 |
| **P3-低** | 审计报告格式问题 | 缺少资料时间戳 | 记录不影响 |

---
