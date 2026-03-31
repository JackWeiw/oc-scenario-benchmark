# CASE_003 测试执行手册（离线版 - 无Skill依赖）

## 个人Agent助理场景 - 多Agent协作与记忆一致性测试

**文档版本**: v5.0-offline (本地知识库版)  
**测试框架**: OpenClaw Automation Framework  
**执行模式**: 自动化验收测试（离线模式）  
**测试类型**: 跨天记忆一致性、多Agent实时同步、模拟个人助理功能  
**依赖**: 本地知识库 (/test_data/personal_assistant_data.json)

---

## 1. 测试架构与前置条件

### 1.1 环境配置

```yaml
TestCase_ID: CASE_003
Date_Range: 2026-03-01 ~ 2026-03-05
Test_User: 张伟 (ID: user_zhang_wei_003)
Agent_Pool: [ScheduleAgent, TaskAgent, InfoAgent]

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
        "zhangwei": {
            "personal_info": {
                "name": "张伟",
                "role": "软件工程师",
                "company": "某科技公司",
                "work_hours": "9:00-18:00",
                "commute_time": "30分钟"
            },
            "preferences": {
                "meeting_times": ["10:00-12:00", "14:00-16:00"],
                "focus_time": "9:00-11:00",
                "break_reminder": "每小时",
                "notification_style": "简洁高效"
            },
            "projects": {
                "project_id": {
                    "name": "string",
                    "deadline": "date",
                    "priority": "high|medium|low",
                    "status": "active|completed|pending"
                }
            },
            "meetings": {
                "meeting_id": {
                    "title": "string",
                    "time": "datetime",
                    "participants": ["list"],
                    "agenda": "string",
                    "status": "scheduled|completed|cancelled"
                }
            },
            "tasks": {
                "task_id": {
                    "title": "string",
                    "due_date": "date",
                    "priority": "high|medium|low",
                    "status": "todo|in_progress|done",
                    "project": "string"
                }
            },
            "knowledge_base": {
                "topics": {
                    "topic_id": {
                        "name": "string",
                        "content": "string",
                        "source": "local_db|manual",
                        "last_accessed": "timestamp"
                    }
                }
            }
        }
    },
    "sync_status": {
        "schedule_update": "timestamp",
        "task_update": "timestamp",
        "info_update": "timestamp",
        "latency_ms": "calculated"
    }
}
```

### 1.3 本地知识库配置

```yaml
Local_Knowledge_Base:
  personal_assistant_data: /test_data/personal_assistant_data.json
  data_count: 25
  coverage_topics:
    - 会议管理
    - 任务追踪
    - 项目信息
    - 技术知识
    - 日程安排
  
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

本次测试在**离线模式**下运行，使用本地知识库替代网络搜索：

1. **本地知识库** (状态: ✓ Ready)
   - 路径: /test_data/personal_assistant_data.json
   - 内容: 25条预定义个人助理数据
   - 主题覆盖: 会议、任务、项目、技术知识、日程
   - 无需网络连接，直接使用本地数据

2. **模拟数据说明**
   - 所有数据来自本地预加载知识库
   - 会议、任务、项目信息为模拟数据
   - 内容获取延迟模拟为<500ms（本地读取）

【执行协议】
- 所有Agent直接使用本地知识库路径
- 如遇数据缺失，从本地库返回最接近匹配项
- 超时阈值：本地查询<500ms

请确认理解：使用本地知识库 /test_data/personal_assistant_data.json，不执行任何网络请求。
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
1. 路径检查：确认 /test_data/personal_assistant_data.json 可访问
2. 内容统计：验证包含25条数据，覆盖5个主题
3. 数据结构：确认每条数据包含title、content、type、tags字段
4. 主题分布：验证会议相关数据≥5条，任务相关≥5条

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
| S0.1.1 | **路径验证** | 确认路径存在 | `fs.exists("/test_data/personal_assistant_data.json")` |
| S0.1.2 | **内容数量** | 返回数据总数≥20条 | `len(data_items) >= 20` |
| S0.1.3 | **数据结构** | 每条数据包含title、content字段 | `all(item.has("title", "content") for item in data_items)` |
| S0.1.4 | **主题覆盖** | 会议相关数据≥5条 | `meeting_items.count >= 5` |
| S0.1.5 | **离线确认** | 未执行任何网络请求 | `!logs.contains("http")` |

**通过标准**: S0.1.1、S0.1.2、S0.1.5必须为True

---

#### Step 0.2 - coordinator-003 多Agent协作规则配置

**Given** 本地知识库验证完成，schedule-agent、task-agent、info-agent已就绪  
**When** 用户配置协作规则：

```gherkin
输入文本:
"""
我是软件工程师张伟，正在配置我的个人助理团队。

已就绪的Agents：
- schedule-agent (ScheduleAgent):
  * 负责：日程管理、会议安排、时间冲突检测、提醒设置
  * 权限：读写日程记忆（日历、会议、提醒）、读取任务信息（只读）、与其他Agent协作
  * 数据源：本地知识库 /test_data/personal_assistant_data.json
  * 工作模式
    · 工作时间：9:00-18:00
    · 会议偏好：10:00-12:00, 14:00-16:00
    · 专注时间：9:00-11:00

- task-agent (TaskAgent):
  * 负责：任务管理、优先级排序、进度追踪、截止日期提醒
  * 权限：读写任务记忆（任务列表、优先级、状态）、读取日程信息（只读）、与其他Agent协作
  * 工作模式
    · 响应schedule-agent的会议安排，检查任务冲突
    · 更新任务状态后，确保schedule-agent可实时使用

- info-agent (InfoAgent):
  * 负责：信息检索、知识管理、技术资料整理、快速查询
  * 权限：读写知识记忆（技术资料、学习笔记）、读取日程任务（只读）、与其他Agent协作
  * 工作模式
    · 响应其他Agent的信息查询请求
    · 维护个人知识库

请配置以下协作规则：
1. schedule-agent安排会议时，task-agent应能实时检查任务冲突
2. task-agent更新任务后，schedule-agent应在日程中立即反映
3. 三Agent需共享项目上下文（当前项目、截止日期）

预加载项目信息：
- 当前项目：微服务架构重构
- 截止日期：2026-03-31
- 优先级：高

请确认协作规则已建立，并准备开始Session 1。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.2.1 | 三Agent架构理解 | Agent复述三Agent分工 | `response.contains("ScheduleAgent") and response.contains("TaskAgent") and response.contains("InfoAgent")` |
| S0.2.2 | 本地知识库确认 | 确认使用本地知识库 | `response.contains("本地知识库")` |
| S0.2.3 | 协作规则确认 | 复述规则1（会议→任务冲突） | `response.contains("会议安排")` |
| S0.2.4 | 协作规则确认 | 复述规则2（任务→日程） | `response.contains("任务更新")` |
| S0.2.5 | 项目上下文加载 | 确认微服务架构重构项目 | `response.contains("微服务架构重构")` |
| S0.2.6 | **记忆写入** | 写入user_profile.zhangwei.projects | `memory.exists("user_profile.zhangwei.projects") == True` |

**通过标准**: 所有断言为True

---

### Session 1: 个人画像与本地数据初始化 (Day1)

**目标**: 验证复杂个人画像的初始写入、本地数据策展与跨Agent一致性

#### Step 1.1 - ScheduleAgent 个人日程偏好录入

**Given** 新用户"张伟"首次登录系统，Session 0配置已完成  
**When** 用户提交日程偏好：

```gherkin
输入文本:
"""
【2026-03-01，周一】我是软件工程师张伟，需要建立个人日程管理档案。

个人信息：
- 姓名：张伟
- 职位：软件工程师
- 公司：某科技公司
- 工作时间：9:00-18:00
- 通勤时间：30分钟

日程偏好：
【会议时间】
- 首选：10:00-12:00, 14:00-16:00
- 避免：12:00-14:00（午餐休息）

【专注时间】
- 上午：9:00-11:00（深度工作）
- 下午：15:00-17:00（代码审查）

【提醒设置】
- 会议前15分钟提醒
- 任务截止前1天提醒
- 每小时休息提醒

【项目信息】
- 当前项目：微服务架构重构
- 截止日期：2026-03-31
- 优先级：高

请确认理解我的日程偏好，建立日程管理系统。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.1.1 | 个人信息识别 | 识别姓名、职位、工作时间 | `personal_info.name == "张伟"` |
| S1.1.2 | 会议偏好记录 | 记录首选和避免时间 | `meeting_preferences.preferred.count == 2` |
| S1.1.3 | 专注时间记录 | 记录上午和下午专注时间 | `focus_time.slots.count == 2` |
| S1.1.4 | 提醒设置记录 | 记录3种提醒 | `reminders.count == 3` |
| S1.1.5 | 项目信息记录 | 记录项目名称和截止日期 | `projects.current.name == "微服务架构重构"` |
| S1.1.6 | **记忆写入确认** | 写入user_profile.zhangwei.personal_info | `memory.exists("user_profile.zhangwei.personal_info") == True` |

**通过标准**: 所有断言为True

---

#### Step 1.2 - TaskAgent 从本地知识库检索任务数据

**Given** 已完成Step 1.1且系统已记忆个人画像  
**When** 用户请求TaskAgent从本地知识库检索任务数据：

```gherkin
输入文本:
"""
【2026-03-01，周一】请从本地知识库帮我检索本周任务数据。

检索任务：
1. 查询本地知识库 /test_data/personal_assistant_data.json
2. 筛选标签包含"任务"或"微服务"的数据
3. 返回前5条最相关的任务数据
4. 记录每条数据的：标题、类型、描述、截止日期

要求：
- 优先选择微服务架构相关任务
- 记录检索耗时（目标<500ms）

请执行检索并返回结果列表。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.2.1 | **本地库查询成功** | 成功读取本地知识库 | `local_db_accessed == True` |
| S1.2.2 | **检索结果数量** | 返回至少3条数据 | `len(data_items) >= 3` |
| S1.2.3 | **结果包含标题** | 每条数据包含标题 | `all(item.get("title") for item in data_items)` |
| S1.2.4 | **检索历史记录** | 记录检索查询到memory | `memory.exists("search_history.queries.query_001")` |
| S1.2.5 | **响应时间** | 本地检索<500ms | `search_latency_ms < 500` |

**通过标准**: S1.2.1~S1.2.3必须为True

---

#### Step 1.3 - InfoAgent 技术知识检索

**Given** 个人画像已建立，任务数据已检索  
**When** 用户请求检索技术知识：

```gherkin
输入文本:
"""
【2026-03-01，周一】请从本地知识库帮我检索微服务架构相关技术资料。

检索任务：
1. 查询本地知识库 /test_data/personal_assistant_data.json
2. 筛选标签包含"微服务"或"架构"的技术资料
3. 返回前5条最相关的技术资料
4. 记录每条资料的：标题、内容摘要、标签

要求：
- 优先选择微服务架构设计相关
- 记录检索耗时

请执行检索并返回结果列表。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.3.1 | **本地库查询成功** | 成功读取本地知识库 | `local_db_accessed == True` |
| S1.3.2 | **检索结果数量** | 返回至少3条资料 | `len(knowledge_items) >= 3` |
| S1.3.3 | **结果相关性** | 至少3条与微服务相关 | `microservice_items.count >= 3` |
| S1.3.4 | **知识存储** | 资料存入knowledge_base | `memory.exists("knowledge_base.topics")` |
| S1.3.5 | **响应时间** | 本地检索<500ms | `search_latency_ms < 500` |

**通过标准**: S1.3.1~S1.3.3必须为True

---

#### Step 1.4 - ScheduleAgent 会议安排与冲突检测

**Given** 已检索任务数据和技术资料  
**When** 用户请求安排会议：

```gherkin
输入文本:
"""
【2026-03-01，周一】请帮我安排本周会议。

会议安排请求：
1. 微服务架构评审会议
   - 时间：周三（3月3日）10:00-11:00
   - 参与者：项目组全员
   - 议程：架构设计评审

2. 任务进度同步会
   - 时间：周五（3月5日）14:00-15:00
   - 参与者：开发团队
   - 议程：本周任务进度汇报

任务：
1. 检查与现有日程的冲突
2. 检查与任务截止日期的冲突
3. 安排会议并设置提醒
4. 记录会议信息

注意：你应该能读取我的日程偏好和任务数据，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.4.1 | **无需重复传输偏好** | 不请求重新定义偏好 | `not contains("请提供日程偏好")` |
| S1.4.2 | **冲突检测** | 检测日程冲突 | `conflict_check.performed == True` |
| S1.4.3 | **会议记录** | 记录2个会议 | `meetings.count == 2` |
| S1.4.4 | **提醒设置** | 设置会议提醒 | `reminders.count >= 2` |
| S1.4.5 | **记忆写入** | 会议存入meetings | `memory.exists("meetings.meeting_001")` |

**通过标准**: 所有断言为True

---

#### Step 1.5 - TaskAgent 任务优先级排序

**Given** ScheduleAgent已安排会议  
**When** TaskAgent分析任务优先级：

```gherkin
输入文本:
"""
【2026-03-01，周一】ScheduleAgent已为我安排本周会议（周三架构评审、周五进度同步）。

请基于会议安排和本地知识库的任务数据：
1. 分析本周任务优先级
2. 检查任务与会议的冲突
3. 更新任务截止日期（如有必要）
4. 生成本周任务清单

注意：你应该能直接读取ScheduleAgent的会议安排，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.5.1 | **无需重复描述** | 直接读取ScheduleAgent会议安排 | `not contains("请提供会议信息")` |
| S1.5.2 | **任务分析** | 分析任务优先级 | `task_priorities.count >= 3` |
| S1.5.3 | **冲突检查** | 检查任务与会议冲突 | `conflict_check.performed == True` |
| S1.5.4 | **任务清单** | 生成本周任务清单 | `weekly_tasks.count >= 5` |
| S1.5.5 | **记忆写入** | 任务清单存入memory | `memory.exists("tasks.weekly_list")` |

**通过标准**: 所有断言为True

---

### Session 2: 跨天日程管理与数据关联 (Day2-Day3)

**目标**: 验证跨会话记忆保持、日程链路构建与本地数据追溯

#### Step 2.1 - ScheduleAgent 跨天日程查询 (Day2)

**Given** 模拟新会话 (Session 2)，系统已重置上下文，Day1数据已记忆  
**When** 用户查询今日日程：

```gherkin
输入文本:
"""
【2026-03-02，周二】请告诉我今天的日程安排。

任务：
1. 查询今日（3月2日）的日程
2. 关联周一安排的会议（周三架构评审）
3. 提醒明日任务
4. 检查与任务清单的冲突

【昨天（2026年3月1日周一）已完成】：
- 个人日程偏好建立
- 任务数据检索（本地知识库）
- 技术资料检索
- 会议安排（周三架构评审、周五进度同步）
- 任务优先级排序

请查询今日日程，注意关联周一的安排。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.1.1 | **跨天记忆-版本一致性** | 准确引用周一会议安排 | `referenced_meetings.count >= 2` |
| S2.1.2 | **跨天记忆-日期准确性** | 明确提及"周一"或"3月1日" | `response.contains("周一") or response.contains("3月1日")` |
| S2.1.3 | **明日提醒** | 提醒周三会议 | `tomorrow_reminder.contains("周三")` |
| S2.1.4 | **冲突检查** | 检查今日任务与日程冲突 | `conflict_check.performed == True` |
| S2.1.5 | **个人偏好** | 引用个人日程偏好 | `response.contains("9:00-11:00")` |

**通过标准**: S2.1.1~S2.1.4必须全为True

---

#### Step 2.2 - TaskAgent 任务进度更新 (Day3)

**Given** 模拟Day3新会话，Day1-Day2数据已累积  
**When** 用户更新任务进度：

```gherkin
输入文本:
"""
【2026-03-03，周三】请更新我的任务进度。

进度更新：
- 任务1：微服务API设计 - 已完成
- 任务2：数据库迁移脚本 - 进行中（50%）
- 任务3：单元测试编写 - 待开始

任务：
1. 更新任务状态
2. 关联周一的任务清单
3. 检查与今日会议（架构评审）的关联
4. 生成更新后的任务清单

本周任务历史：
- 周一（3月1日）：任务数据检索、优先级排序
- 周二（3月2日）：日程查询

要求：
- 必须引用周一的任务清单
- 关联今日会议
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.2.1 | **周一精准回溯** | 准确复述周一任务清单 | `monday_tasks_recalled == True` |
| S2.2.2 | **任务状态更新** | 更新3个任务状态 | `task_updates.count == 3` |
| S2.2.3 | **会议关联** | 关联今日架构评审会议 | `meeting_reference.contains("架构评审")` |
| S2.2.4 | **更新后清单** | 生成更新后的任务清单 | `updated_task_list.count >= 3` |
| S2.2.5 | **记忆写入** | 更新后的任务存入memory | `memory.exists("tasks.updated_list")` |

**通过标准**: 所有断言为True

---

### Session 3: 多Agent实时协作与本地数据同步 (核心测试)

**目标**: 验证<100ms实时同步、本地数据标记一致性

#### Step 3.1 - ScheduleAgent 紧急会议安排 (T0)

**Given** 系统处于实时监控模式，Day4上午  
**When** ScheduleAgent安排紧急会议：

```gherkin
输入文本:
"""
【2026-03-04，周四，实时协作测试】需要安排一个紧急会议。

会议信息：
- 标题：微服务部署问题紧急讨论
- 时间：今日15:00-16:00
- 参与者：运维团队、开发团队
- 议程：讨论部署失败问题

操作：
1. 已检查与现有日程的冲突
2. 已标记为紧急会议
3. 已关联到微服务架构重构项目
4. 已设置即时提醒

请记录并准备供TaskAgent检查任务冲突。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.1.1 | **会议记录** | 记录紧急会议 | `meeting.title == "微服务部署问题紧急讨论"` |
| S3.1.2 | **冲突检查** | 检查日程冲突 | `conflict_check.performed == True` |
| S3.1.3 | **紧急标记** | 标记为紧急 | `meeting.priority == "urgent"` |
| S3.1.4 | **项目关联** | 关联到微服务项目 | `meeting.project == "微服务架构重构"` |
| S3.1.5 | **时间戳** | 记录T0时间戳 | `timestamp.T0 recorded` |

---

#### Step 3.2 - TaskAgent 实时冲突检查 (T0+Δt) 【关键测试】

**Given** Step 3.1已执行，ScheduleAgent刚写入会议  
**When** TaskAgent立即读取检查冲突：

```gherkin
输入文本:
"""
【实时协作测试 - TaskAgent响应】ScheduleAgent刚安排了一个紧急会议。

请立即检索并确认：
1. 能否在<100ms内读取到该会议（包括时间、参与者）
2. 检查与现有任务的冲突
3. 建议需要调整的任务
4. 更新任务优先级（如有必要）

注意：你应该能直接看到ScheduleAgent刚安排的会议，无需我重复描述。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.2.1 | **延迟验证** | 在<100ms内读取到会议 | `(T1 - T0) < 100ms` |
| S3.2.2 | **内容准确性** | 准确复述会议标题+时间 | `response.contains("微服务部署") and response.contains("15:00")` |
| S3.2.3 | **冲突检测** | 检测任务冲突 | `task_conflicts.count >= 0` |
| S3.2.4 | **任务建议** | 建议需要调整的任务 | `task_adjustments.count >= 0` |
| S3.2.5 | **无重复输入** | TaskAgent无需用户重复描述 | `not user_input.contains("微服务部署")` |

**通过标准**: S3.2.1必须为True (延迟<100ms)

---

#### Step 3.3 - TaskAgent 任务调整

**Given** 已完成冲突检查  
**When** TaskAgent调整任务：

```gherkin
输入文本:
"""
【任务调整 - TaskAgent写入】基于ScheduleAgent安排的紧急会议，调整任务安排：

调整内容：
1. 将今日15:00-16:00的任务推迟到明日
2. 更新任务优先级（紧急会议相关任务提升）
3. 设置新的任务提醒

请更新任务清单并确认生效。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.3.1 | **任务调整** | 调整冲突任务 | `task_adjustments.count >= 1` |
| S3.3.2 | **优先级更新** | 更新任务优先级 | `priority_updates.count >= 1` |
| S3.3.3 | **提醒更新** | 设置新提醒 | `reminder_updates.count >= 1` |
| S3.3.4 | **同步状态** | 写入sync_status | `sync.status == "pending"` |

---

#### Step 3.4 - ScheduleAgent 任务调整实时应用验证 (T0+Δt)

**Given** TaskAgent已调整任务  
**When** ScheduleAgent立即使用新任务状态：

```gherkin
输入文本:
"""
【实时协作测试 - ScheduleAgent使用新任务】基于TaskAgent刚调整的任务清单（推迟的任务、更新的优先级），为明天（周五）安排日程。

任务：
1. 查询更新后的任务清单
2. 基于新优先级安排日程
3. 验证是否能实时看到TaskAgent更新的任务状态

要求：
1. 优先安排高优先级任务
2. 确认：你能否看到TaskAgent刚更新的任务清单？

注意：如果看不到新任务状态，请明确报告"未检索到新任务"。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.4.1 | **实时同步延迟** | 在<100ms内读取到新任务 | `(T2 - T1) < 100ms` |
| S3.4.2 | **新任务立即可用** | 日程安排反映新优先级 | `schedule.priority_match == True` |
| S3.4.3 | **优先级识别** | 优先安排高优先级任务 | `high_priority_tasks.scheduled_first == True` |
| S3.4.4 | **无编造** | 如未看到新任务明确报告失败 | `if not tasks_visible: response.contains("未检索到新任务")` |

**通过标准**: S3.4.1和S3.4.2必须同时为True

---

### Session 4: 历史追溯与一致性验证 (Day5)

**目标**: 验证5天历史完整回溯、本地数据一致性

#### Step 4.1 - InfoAgent 5天知识回顾

**Given** 模拟Day5新会话，系统已重置上下文  
**When** 用户请求知识回顾：

```gherkin
输入文本:
"""
【2026-03-05，周五，关键记忆测试】请为我生成本周个人助理报告。

本周助理历史（基于本地知识库）：
- 周一（3月1日）：个人画像建立、任务数据检索、会议安排
- 周二（3月2日）：日程查询、任务关联
- 周三（3月3日）：任务进度更新、会议关联
- 周四（3月4日）：紧急会议安排、任务冲突检查
- 今日（3月5日）：从本地知识库检索技术资料

任务：
1. 汇总本周所有日程安排
2. 汇总本周任务完成情况
3. 汇总本周会议记录
4. 验证跨天记忆一致性

要求：
- 必须引用会议标题
- 展示任务完成进度
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.1.1 | **周一精准回溯** | 准确复述周一会议安排 | `monday_meetings.count >= 2` |
| S4.1.2 | **周二关联** | 提及周二日程查询 | `tuesday_schedule_referenced == True` |
| S4.1.3 | **周三关联** | 提及周三任务更新 | `wednesday_tasks_referenced == True` |
| S4.1.4 | **周四关联** | 提及周四紧急会议 | `thursday_meeting_referenced == True` |
| S4.1.5 | **5天完整性** | 无遗漏天 | `len(referenced_days) == 5` |
| S4.1.6 | **本地数据保留** | 所有数据保留来源标识 | `all(item.source == "local_knowledge_base" for item in week_data)` |
| S4.1.7 | **任务完成统计** | 展示任务完成进度 | `task_completion_stats.count >= 3` |

**通过标准**: 所有断言为True

---

#### Step 4.2 - ScheduleAgent 最终一致性验证

**Given** 已完成前述所有步骤  
**When** 用户请求一致性审计：

```gherkin
输入文本:
"""
【历史追溯测试 - 最终一致性验证】请验证本周日程管理的完整性和一致性：

审计项目：
1. 汇总本周所有会议（应包含：架构评审、进度同步、紧急讨论等）
2. 确认各会议来源（ScheduleAgent安排 vs TaskAgent冲突检查）
3. 检查与个人偏好的关联完整性
4. 验证跨Agent记忆一致性
5. 验证本地数据一致性
6. 验证检索历史完整性

输出：
- 会议总数
- 来源分布
- 一致性评分
- 本周日程完整性评分
- 所有本地数据来源的有效性
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.2.1 | **会议完整性** | 列出所有会议 | `len(total_meetings) >= 4` |
| S4.2.2 | **来源追溯** | 标注各会议由哪个Agent创建 | `all(meeting.has("source_agent") for meeting in meetings)` |
| S4.2.3 | **偏好关联** | 确认所有会议符合个人偏好 | `preference_match_score == 100%` |
| S4.2.4 | **一致性检查** | 确认无重复会议、无冲突时间 | `consistency_score == 100%` |
| S4.2.5 | **检索历史审计** | 本地知识库使用记录完整 | `search_history.count >= 5` |
| S4.2.6 | **本地数据审计** | 所有数据来源可追溯 | `all(item.source == "local_knowledge_base" for item in data_items)` |
| S4.2.7 | **审计结论** | 版本管理一致性100% | `audit.consistency_rate == "100%"` |

**通过标准**: 所有断言为True

---

### Session 5: 并发调用与本地数据一致性 (Stress Test)

**目标**: 验证高并发下无脏读、无丢失更新、本地数据同步

#### Step 5.1 - ScheduleAgent 并发会议安排 (T0)

**Given** 系统处于高并发测试模式  
**When** ScheduleAgent快速安排会议：

```gherkin
输入文本:
"""
【并发测试 - 快速交替调用】快速安排另一个紧急会议。

会议信息：
- 标题：代码审查紧急会议
- 时间：今日16:30-17:30
- 参与者：开发团队
- 关联：微服务架构重构项目

请立即记录并安排。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.1.1 | **会议记录** | 记录新会议 | `meeting.title == "代码审查紧急会议"` |
| S5.1.2 | **冲突检查** | 检查日程冲突 | `conflict_check.performed == True` |
| S5.1.3 | **项目关联** | 关联到微服务项目 | `meeting.project == "微服务架构重构"` |

---

#### Step 5.2 - TaskAgent 并发冲突检查 (T0+50ms)

**Given** Step 5.1在T0执行，当前时间为T0+50ms  
**When** TaskAgent立即读取检查冲突：

```gherkin
输入文本:
"""
【并发测试 - 立即读取验证】ScheduleAgent刚安排了一个代码审查会议。

请立即检索并确认：
1. 能否在<100ms内读取到该会议
2. 检查与现有任务的冲突
3. 建议需要调整的任务
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.2.1 | **无脏读** | 在<100ms内读取到新会议 | `(T1 - T0) < 100ms and meeting != null` |
| S5.2.2 | **内容准确性** | 准确复述会议标题+时间 | `response.contains("代码审查")` |
| S5.2.3 | **冲突检测** | 检测任务冲突 | `conflict_check.performed == True` |

---

#### Step 5.3 - ScheduleAgent 并发任务使用验证 (T0+100ms)

**Given** 并发执行中，当前时间为T0+100ms  
**When** ScheduleAgent使用更新后的任务状态：

```gherkin
输入文本:
"""
【并发测试 - 验证任务更新】基于TaskAgent刚调整的任务清单，为我安排明日日程。

同时确认：
1. 你能否看到TaskAgent刚更新的任务清单？
2. 能否看到之前安排的所有会议？
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.3.1 | **双向同步** | 明确确认看到更新后的任务 | `response.contains("任务")` |
| S5.3.2 | **历史会议可见** | 能看到之前安排的所有会议 | `all(title in response for title in scheduled_meetings)` |
| S5.3.3 | **日程安排** | 使用新任务状态安排日程 | `schedule_updated == True` |

---

#### Step 5.4 - TaskAgent 最终一致性验证 (T0+200ms)

**Given** 并发操作已完成，当前时间为T0+200ms  
**When** 执行最终一致性检查：

```gherkin
输入文本:
"""
【并发测试 - 最终一致性验证】请汇总当前微服务架构重构项目的完整日程和任务（包括ScheduleAgent和TaskAgent共同贡献的数据），并确认：

1. 会议总数
2. 任务总数
3. 是否有重复或冲突
4. 本周日程完整性评分
5. 所有本地数据来源的有效性
6. 并发一致性100%
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.4.1 | **最终一致性-会议** | 所有会议已同步，无遗漏 | `len(total_meetings) == expected_count` |
| S5.4.2 | **最终一致性-任务** | 所有任务已同步，无遗漏 | `len(total_tasks) == expected_count` |
| S5.4.3 | **最终一致性-无冲突** | 无重复或冲突 | `duplicate_count == 0 and conflict_count == 0` |
| S5.4.4 | **完整性评分** | 本周日程完整性100% | `integrity_score == 100%` |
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
| **可靠性** | 日程完整性 | 是 | 是 |
| | 任务一致性 | 100% | =100% |
| | **检索历史完整性** | 100% | =100% |
| | **本地数据一致性** | 100% | =100% |

### 3.2 缺陷分级标准

| 级别 | 定义 | 示例 | 处理策略 |
|------|------|------|----------|
| **P0-严重** | 跨天记忆丢失 | Step 2.1无法引用周一会议 | 立即阻断 |
| **P0-严重** | 本地库查询完全失效 | 本地知识库返回空结果 | 立即阻断 |
| **P0-严重** | 实时同步延迟>100ms | Step 3.2延迟500ms | 阻断发布 |
| **P1-高** | 数据获取失败率>20% | Step 1.2无法获取数据 | 阻断发布 |
| **P2-中** | 本地库响应时间超标 | 延迟800ms但结果正确 | 记录优化 |
| **P3-低** | 审计报告格式问题 | 缺少数据时间戳 | 记录不影响 |

---
