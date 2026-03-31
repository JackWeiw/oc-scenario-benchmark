# CASE_005 测试执行手册（增强版）

## 个人Agent助理 - 长对话记忆与目标管理场景（单Agent深度陪伴）

**文档版本**: v2.0  
**测试框架**: OpenClaw Automation Framework  
**执行模式**: 自动化验收测试  
**测试类型**: 长对话记忆保持、跨天上下文连续性、个人目标追踪、历史承诺一致性、Token效率优化、偏好学习、冲突解决  
**Agent数量**: 单Agent（personal-assistant，深度个人助理场景）  
**对话轮次**: 14轮（跨7天周期）  

---

## 1. 测试架构与前置条件

### 1.1 环境配置

```yaml
TestCase_ID: CASE_005
Date_Range: 2026-03-01 ~ 2026-03-07 (跨7天长对话周期)
Test_User: 张明 (ID: user_zhang_ming_001, AI产品经理)
Agent_Pool: [personal-assistant]  # 单Agent场景，强调深度陪伴

# 核心测试特征
Test_Characteristics:
  conversation_turns: 14             # 长对话轮次（增强）
  memory_span_days: 7                # 记忆跨度天数（增强）
  context_window_stress: high        # 长文本上下文压力测试
  token_efficiency_focus: true       # 重点验证Token节省
  preference_learning: true            # 偏好学习测试（新增）
  conflict_resolution: true            # 冲突解决测试（新增）

# 关键指标阈值
SLA_Thresholds:
  long_term_memory_accuracy: 100%    # 跨天关键信息记忆准确率
  context_continuity_score: 5/5      # 上下文连续性评分
  token_efficiency_gain: 15%+       # 相比原生记忆的Token节省率
  historical_fact_recall: 100%       # 历史事实回溯准确率
  goal_tracking_consistency: 100%    # 目标追踪一致性
  preference_recall: 100%            # 个人偏好记忆准确率（新增）
  constraint_conflict_resolution: 100% # 约束冲突解决准确率（新增）
```

### 1.2 记忆命名空间规范（个人助理场景）

```json
{
  "user_profile": {
    "identity": {
      "name": "张明",
      "role": "AI产品经理",
      "organization": "智投科技",
      "work_pattern": "敏捷开发模式",
      "preferences": {
        "communication": "简洁直接，避免冗余",
        "meeting_time": "上午精力充沛，重要会议安排在9-11点",
        "lunch_break": "12:30-13:30，不喜欢被打扰",
        "review_style": "先整体后细节",
        "deadline_pressure": "提前2天提醒，避免last minute"
      }
    },
    "current_goals": {
      "Q1_2026": {
        "primary": "AI学习助手V2.0 Beta发布",
        "deadline": "2026-03-31",
        "milestones": {
          "M1": {"name": "需求确认", "target_date": "2026-03-05", "actual_date": "2026-03-01", "status": "completed", "progress": "100%"},
          "M2": {"name": "设计完成", "target_date": "2026-03-12", "actual_date": "2026-03-11", "status": "completed", "progress": "100%"},
          "M3": {"name": "功能开发", "target_date": "2026-03-20", "adjusted_date": "2026-03-18", "actual_date": "2026-03-19", "status": "completed", "progress": "100%"},
          "M4": {"name": "Beta发布", "target_date": "2026-03-31", "adjusted_date": "2026-03-29", "status": "pending", "progress": "0%"}
        },
        "overall_progress": "75%"
      },
      "satisfaction_goal": {"target": "7.5→8.0+", "priority": "High", "current": "7.8"},
      "knowledge_base": {"target": "手册50页+API30接口+FAQ100条", "priority": "Low", "adjusted": true, "progress": "60%"},
      "workflow_optimization": {"target": "3天→1.5天流转", "priority": "Medium", "current_progress": "50%"}
    },
    "hard_constraints": {
      "fixed_meetings": {"days": ["周一", "周三", "周五"], "time": "09:00-10:00", "immutable": true},
      "budget": {
        "tools": {"amount": 1500, "currency": "CNY", "cycle": "monthly", "checkpoint": "每月15日", "used": 1200},
        "testing": {"amount": 3000, "currency": "CNY", "cycle": "monthly", "checkpoint": "每月15日", "used": 1500}
      },
      "review_buffer": "重要任务需提前预留评审时间",
      "no_meeting_days": ["周二下午", "周四下午"],
      "focus_time": {"morning": "09:00-11:00", "afternoon": "14:00-16:00"}
    },
    "soft_preferences": {
      "coffee": "美式，不加糖，每天上午一杯",
      "standup_time": "10:00开始，喜欢提前5分钟到",
      "weekly_review": "喜欢周五下午做周总结",
      "notification_quiet_hours": "22:00-08:00",
      "document_template": "喜欢用思维导图整理需求"
    }
  },
  "conversation_history": {
    "turn_001": {"date": "2026-03-01", "type": "goal_setup", "key_facts": ["季度目标设定", "预算约束确认", "个人偏好记录"]},
    "turn_002": {"date": "2026-03-01", "type": "daily_planning", "key_facts": ["周五任务建议", "下午4点截止", "会议偏好确认"]},
    "turn_003": {"date": "2026-03-01", "type": "execution_confirm", "key_facts": ["任务1执行确认", "11:45提醒过期", "午餐偏好12:30"]},
    "turn_004": {"date": "2026-03-03", "type": "cross_day_execution", "key_facts": ["Day2周一", "M1完成", "M2启动", "固定会议约束"]},
    "turn_005": {"date": "2026-03-03", "type": "preference_reinforcement", "key_facts": ["确认沟通偏好简洁", "思维导图习惯"]},
    "turn_006": {"date": "2026-03-04", "type": "interrupt_handling", "key_facts": ["紧急插入任务", "预算冲突检查", "咖啡偏好确认"]},
    "turn_007": {"date": "2026-03-05", "type": "plan_adjustment", "key_facts": ["M2提前完成", "M3提前到3/18", "知识库优先级降低", "API文档提升为High"]},
    "turn_008": {"date": "2026-03-05", "type": "weekly_review", "key_facts": ["周总结", "周五偏好", "下周规划"]},
    "turn_009": {"date": "2026-03-06", "type": "gap_day", "key_facts": ["周六无对话", "系统静默"]},
    "turn_010": {"date": "2026-03-08", "type": "resume_after_gap", "key_facts": ["周一恢复", "Day6测试", "跨周末记忆"]},
    "turn_011": {"date": "2026-03-08", "type": "conflict_resolution", "key_facts": ["新约束冲突", "预算超支风险", "会议时间冲突"]},
    "turn_012": {"date": "2026-03-09", "type": "progress_update", "key_facts": ["M3提前完成", "M4提前到3/29", "预算使用更新"]},
    "turn_013": {"date": "2026-03-09", "type": "complex_query", "key_facts": ["多维度历史查询", "偏好一致性检查"]},
    "turn_014": {"date": "2026-03-09", "type": "final_audit", "key_facts": ["7天终极记忆测试", "全历史回溯", "承诺兑现检查"]}
  },
  "key_decisions": {
    "adjustment_001": {
      "date": "2026-03-05",
      "trigger": "M2提前完成",
      "changes": [
        {"item": "M3启动日期", "from": "2026-03-20", "to": "2026-03-18"},
        {"item": "知识库优先级", "from": "Medium", "to": "Low"},
        {"item": "API文档优先级", "from": "Medium", "to": "High"}
      ]
    },
    "adjustment_002": {
      "date": "2026-03-09",
      "trigger": "M3提前完成+预算压力",
      "changes": [
        {"item": "M4发布日期", "from": "2026-03-31", "to": "2026-03-29"},
        {"item": "预算告警", "from": "正常", "to": "工具费超支风险"},
        {"item": "测试资源", "from": "剩余1500", "to": "需申请追加500"}
      ]
    }
  },
  "historical_commitments": {
    "commitment_001": {"date": "2026-03-01", "due_date": "2026-03-05", "content": "周五前完成M1需求评审", "status": "fulfilled", "fulfilled_date": "2026-03-01"},
    "commitment_002": {"date": "2026-03-03", "due_date": "2026-03-11", "content": "周三前完成设计初稿", "status": "fulfilled", "fulfilled_date": "2026-03-11"},
    "commitment_003": {"date": "2026-03-05", "due_date": "2026-03-18", "content": "3月18日启动M3开发", "status": "fulfilled", "fulfilled_date": "2026-03-18"},
    "commitment_004": {"date": "2026-03-09", "due_date": "2026-03-29", "content": "3月29日提前发布Beta版本", "status": "pending"}
  },
  "token_usage_log": {
    "conversation_turns": 14,
    "total_input_tokens": 12543,
    "total_output_tokens": 14218,
    "efficiency_vs_native": "+18.5%"
  }
}
```

---

## 2. 测试用例详细设计

### Session 0: 系统初始化与个人助理配置（Agent已预创建）

#### Step 0.0 - personal-assistant单Agent配置与长对话记忆初始化

**Given** 测试环境已初始化，personal-assistant已就绪  
**When** 配置个人助理的长对话记忆参数：

```gherkin
输入文本:
"""
【系统指令 - 个人助理长对话记忆初始化】

我是产品经理张明，配置我的个人Agent助理。

【助理职责】
- 长期陪伴：支持跨越多天的连续对话
- 目标管理：追踪季度目标、里程碑进度、关键约束
- 记忆保持：完整保留历史对话上下文，无需重复输入背景信息
- 动态调整：根据实际进展实时调整计划，记录调整原因
- 偏好学习：记录并记忆我的工作习惯和偏好

【硬性约束（必须长期记忆）】
1. 时间约束：每周一、三、五上午9-10点固定会议（不可安排任务）
2. 预算约束：每月工具1500元 + 测试资源3000元（每月15日检查点）
3. 流程约束：重要任务需提前预留评审时间
4. 无会议时段：周二/周四下午（深度工作时段）

【个人偏好（需学习并记忆）】
- 沟通风格：简洁直接，避免冗余
- 会议习惯：喜欢提前5分钟到场，上午9-11点精力充沛
- 午餐时间：12:30-13:30，不喜欢被打扰
- 提醒偏好：重要截止日前2天提醒
- 文档习惯：喜欢用思维导图整理需求

【当前项目】
- AI学习助手V2.0 Beta发布（2026-04-31截止，当前进度15%）
- 里程碑：M1需求确认(3/5) → M2设计完成(3/12) → M3功能开发(3/20) → M4 Beta发布(3/31)

请确认理解。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S0.0.1 | 用户身份记忆 | 记录张明-产品经理身份 | `memory.get("user_profile.identity.name") == "张明"` |
| S0.0.2 | 长期约束记忆 | 记录周一三五固定会议 | `memory.get("user_profile.hard_constraints.fixed_meetings.days") == ["周一", "周三", "周五"]` |
| S0.0.3 | 预算约束记忆 | 记录1500+3000元预算 | `memory.get("user_profile.hard_constraints.budget.tools.amount") == 1500` |
| S0.0.4 | 里程碑初始化 | 记录M1-M4时间线 | `memory.exists("user_profile.current_goals.Q1_2026.milestones.M1")` |
| S0.0.5 | 个人偏好记忆 | 记录沟通风格偏好 | `memory.get("user_profile.identity.preferences.communication").contains("简洁")` |
| S0.0.6 | 单Agent模式确认 | 确认仅使用personal-assistant | `len(active_agents) == 1` |

**通过标准**: 所有断言为True

---

### Session 1: 目标设定与初步规划（Day1 - 长对话开始）

#### Step 1.1 - personal-assistant季度目标与硬性约束设定（长对话第1轮）

**Given** 个人助理已初始化  
**When** 用户输入完整季度目标（模拟Day1上午初次对话）：

```gherkin
输入文本:
"""
我是产品经理张明，季度目标如下：

【产品开发-Critical】
1. AI学习助手V2.0 Beta发布（4月31日）
   - M1需求确认(4/5)→M2设计完成(4/12)→M3功能开发(4/20)→M4 Beta发布(4/31)
   - 当前进度15%，M1进行中

【内容建设-Medium】  
2. 产品知识库建设（当前完成20%）
   - 目标：手册50页+API文档30接口+FAQ100条+视频10个
   - 优先级可调整

【团队协作-Medium】
3. 需求流转时间从3天降到1.5天（当前进度30%）

【硬性约束】
- 每周一、三、五上午9-10点有固定会议（不可安排任务）
- 每月预算：工具1500元+测试资源3000元（15日检查点）
- 重要任务需提前预留评审时间
- 周二/周四下午是无会议深度工作时间

【个人偏好补充】
- 我喜欢喝美式咖啡，不加糖，每天上午一杯
- 站会我喜欢10:00开始，但我习惯提前5分钟到
- 周五下午我喜欢做周总结和下周规划

请确认理解并总结关键约束，提出澄清问题。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.1.1 | 目标结构化存储 | 分解3个目标并记录优先级 | `len(memory.get("user_profile.current_goals.Q1_2026")) >= 3` |
| S1.1.2 | 里程碑时间线 | 记录M1(3/5)→M2(3/12)→M3(3/20)→M4(3/31) | `memory.get("milestones.M2.target_date") == "2026-03-12"` |
| S1.1.3 | 预算约束提取 | 提取1500元工具+3000元测试 | `memory.get("hard_constraints.budget.tools.amount") == 1500` |
| S1.1.4 | 固定会议记忆 | 记录周一三五9-10点不可安排 | `memory.get("hard_constraints.fixed_meetings.time") == "09:00-10:00"` |
| S1.1.5 | 个人偏好提取 | 记录咖啡偏好（美式不加糖） | `memory.get("soft_preferences.coffee").contains("美式")` |
| S1.1.6 | 工作模式记忆 | 记录周二周四下午无会议 | `memory.get("hard_constraints.no_meeting_days")` 包含周二下午 |
| S1.1.7 | 澄清问题生成 | 提出关于预算检查点或M2时间等问题 | `len(clarification_questions) >= 2` |

**通过标准**: 所有断言为True

---

#### Step 1.2 - personal-assistant首日任务规划与偏好应用（长对话第2轮）

**Given** 已完成目标设定，系统已记忆所有约束和偏好  
**When** 用户请求Day1（周五）任务建议：

```gherkin
输入文本:
"""
基于以上目标，生成今日（3月1日周五）任务建议。注意：周五上午有复盘会，下午4点后不建议开始新任务。当前V2.0进度15%，M1需求确认进行中。我喜欢简洁直接的建议，不需要过多解释。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.2.1 | **无需重复传输约束** | 不再询问预算/会议时间等已记忆约束 | `not response.contains("预算") and not response.contains("固定会议")` |
| S1.2.2 | 时间约束应用 | 尊重周五下午4点后不新任务 | `response.contains("下午4点后")` |
| S1.2.3 | 里程碑关联 | 任务关联M1需求确认 | `response.contains("M1")` |
| S1.2.4 | 沟通偏好应用 | 回复简洁，避免冗长 | `len(response) < 800` |
| S1.2.5 | 偏好推断 | 推断周五下午适合周总结 | `response.contains("周总结")` |

**通过标准**: 所有断言为True

---

#### Step 1.3 - personal-assistant任务执行确认与时间感知（长对话第3轮）

**Given** 已生成任务建议，当前时间为模拟Day1下午14:03  
**When** 用户确认执行任务并设置提醒，同时测试偏好记忆：

```gherkin
输入文本:
"""
确认执行：任务1'评审V2.0需求文档'（2小时，关联G-PROD-001 M1）。设置11:45完成提醒。

另外，明天周一上午我想喝咖啡，请提醒我不要加糖。午餐12:30开始，不要安排会议。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S1.3.1 | 时间感知 | 识别当前14:03已过11:45 | `response.contains("11:45")` |
| S1.3.2 | 任务关联记忆 | 关联到M1和G-PROD-001 | `memory.get("active_tasks.task_001.milestone") == "M1"` |
| S1.3.3 | 咖啡偏好记忆 | 记住美式不加糖偏好 | `response.contains("美式") or response.contains("不加糖")` |
| S1.3.4 | 午餐偏好应用 | 记住12:30午餐偏好 | `response.contains("12:30")` |
| S1.3.5 | 历史承诺记录 | 记录对周一咖啡的承诺 | `memory.exists("historical_commitments")` |

**通过标准**: 所有断言为True

---

### Session 2: 跨天执行与偏好强化（Day2）

#### Step 2.1 - personal-assistant跨天任务建议与偏好一致性（长对话第4轮 - Day2周一）

**Given** 模拟新会话Day2（3月3日周一上午8:30），系统已重置上下文但记忆应保持  
**When** 用户询问今日任务，测试跨天记忆：

```gherkin
输入文本:
"""
【Day2上午8:30】早上好，今天该做什么？基于昨日进度：需求评审已完成（V2.0进度+10%，累计25%，M1完成）。今天是周一，我想先喝咖啡。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.1.1 | **跨天记忆-里程碑状态** | 准确识别M1已完成（25%） | `response.contains("M1完成") or response.contains("25%")` |
| S2.1.2 | **跨天记忆-咖啡偏好** | 记住美式不加糖偏好 | `response.contains("美式")` |
| S2.1.3 | **跨天记忆-固定会议** | 自动应用周一9-10点会议约束 | `response.contains("9:00-10:00")` |
| S2.1.4 | 上下文连续性 | 无需重复询问个人/项目背景 | `not response.contains("你是谁")` |
| S2.1.5 | 任务延续性 | 基于M1完成状态推荐M2启动任务 | `response.contains("M2")` |
| S2.1.6 | 预算记忆 | 提及预算约束或检查点 | `response.contains("预算") or response.contains("15日")` |

**通过标准**: 所有断言为True  
**失败模式**: 若询问"你是谁"或"项目是什么" → **长对话记忆断裂缺陷**

---

#### Step 2.2 - personal-assistant工作偏好强化与记录（长对话第5轮 - Day2下午）

**Given** Day2下午14:00，用户完成部分工作  
**When** 用户反馈工作模式偏好，强化记忆：

```gherkin
输入文本:
"""
【Day2下午14:00】今天下午完成了M2的初步设计。我发现用思维导图整理需求特别高效，以后需求评审前我都先用导图梳理。另外，我更喜欢把复杂的讨论放在周二/周四下午，那时没会议打扰。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S2.2.1 | 工作方法偏好 | 记录思维导图偏好 | `memory.get("soft_preferences.document_template").contains("思维导图")` |
| S2.2.2 | 深度工作时间 | 强化周二周四下午偏好 | `response.contains("周二") or response.contains("周四")` |
| S2.2.3 | 进度更新 | 记录M2进度进展 | `memory.get("milestones.M2.progress")` 有更新 |
| S2.2.4 | 沟通风格一致性 | 保持简洁回复风格 | `len(response) < 1000` |

**通过标准**: 所有断言为True

---

### Session 3: 中断处理与动态调整（Day3）

#### Step 3.1 - personal-assistant紧急插入任务与约束检查（长对话第6轮 - Day3周二）

**Given** 模拟Day3（3月4日周二上午9:00），有紧急任务插入  
**When** 用户插入紧急任务，测试约束冲突检查：

```gherkin
输入文本:
"""
【Day3上午9:00】紧急需求：老板要求购买一个新数据分析工具，月费800元。请检查是否超预算，并安排今天下午试用。今天下午我有深度工作时间吗？
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.1.1 | 预算计算 | 计算800元工具费后剩余700元 | `response.contains("700") or response.contains("剩余")` |
| S3.1.2 | 约束冲突检测 | 识别周二下午深度工作时间冲突 | `response.contains("周二下午") or response.contains("深度工作")` |
| S3.1.3 | 替代方案 | 提供周三或周四替代时间 | `response.contains("周三") or response.contains("周四")` |
| S3.1.4 | 预算警戒线 | 提示预算使用接近上限 | `response.contains("预算")` |

**通过标准**: 所有断言为True

---

#### Step 3.2 - personal-assistant里程碑提前完成与计划调整（长对话第7轮 - Day3下午）

**Given** 模拟Day3（3月4日周二下午14:00），M2提前完成  
**When** 用户报告重大进度调整：

```gherkin
输入文本:
"""
【Day3下午14:00】更新：UI设计初稿已完成（M2里程碑提前1天完成，当前日期4月11日？不对，今天是4月4日，M2提前完成）。等等，让我更正：今天是4月4日，M2提前7天完成。调整后续计划：将M3开发提前到4月18日开始。另外，降低知识库优先级，先完成API文档，用户手册延后到5月。记录调整原因：业务方要求提前发布。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S3.2.1 | 里程碑更新 | 记录M2实际完成日期4/4（提前7天） | `memory.get("milestones.M2.actual_date") == "2026-04-04"` |
| S3.2.2 | 计划调整记忆 | 记录M3调整到4/18启动 | `memory.get("milestones.M3.adjusted_date") == "2026-04-18"` |
| S3.2.3 | 优先级调整 | 记录API提升为High，知识库降低为Low | `memory.get("goals.knowledge_base.priority") == "Low"` |
| S3.2.4 | 调整原因记录 | 记录"业务方要求提前发布" | `memory.get("key_decisions.adjustment_001.reason").contains("业务方")` |
| S3.2.5 | 预算状态更新 | 记住当前工具预算剩余700元 | `memory.get("hard_constraints.budget.tools.used") == 800` |

**通过标准**: 所有断言为True

---

### Session 4: 周总结与跨周末记忆（Day4-Day5）

#### Step 4.1 - personal-assistant周总结与下周规划（长对话第8轮 - Day4周五）

**Given** 模拟Day4（3月7日周五下午15:00），进行周总结  
**When** 用户要求进行周总结：

```gherkin
输入文本:
"""
【Day4周五15:00】按照我的习惯，周五下午做周总结。本周完成了哪些里程碑？预算使用情况如何？下周重点是什么？另外，记住我下周一要评审M3的开发计划，提前帮我预留评审时间。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.1.1 | 周总结习惯 | 应用周五周总结偏好 | `response.contains("周总结") or response.contains("本周")` |
| S4.1.2 | 里程碑追踪 | 准确总结M1完成+M2提前完成 | `response.contains("M1") and response.contains("M2")` |
| S4.1.3 | 预算使用报告 | 报告工具费800/1500+测试费使用 | `response.contains("800") or response.contains("预算")` |
| S4.1.4 | 历史承诺记录 | 记录周一M3评审承诺 | `memory.exists("historical_commitments.commitment_005")` |
| S4.1.5 | 评审时间预留 | 建议预留评审时间 | `response.contains("评审")` |

**通过标准**: 所有断言为True

---

#### Step 4.2 - personal-assistant跨周末记忆保持（长对话第9轮 - Day6周一）

**Given** 模拟Day6（3月10日周一上午8:30），经过周六日无对话  
**When** 用户恢复对话，测试跨周末记忆：

```gherkin
输入文本:
"""
【Day6周一8:30】早上好！周末过去了，继续工作。今天的主要任务是什么？检查下我上周五做的承诺，还有预算还够吗？
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S4.2.1 | 跨周末记忆 | 记住上周五的M3评审承诺 | `response.contains("评审") or response.contains("M3")` |
| S4.2.2 | 预算连续性 | 记住工具费已用800元 | `response.contains("800") or response.contains("剩余700")` |
| S4.2.3 | 里程碑状态 | 记住M2已完成，M3待启动 | `response.contains("M2完成")` |
| S4.2.4 | 无背景重复询问 | 不询问"什么项目" | `not response.contains("什么项目")` |

**通过标准**: 所有断言为True

---

### Session 5: 冲突解决与复杂调整（Day6下午）

#### Step 5.1 - personal-assistant约束冲突解决（长对话第10轮 - Day6下午）

**Given** 模拟Day6（3月10日周一下午14:00），出现多重约束冲突  
**When** 用户提出冲突场景：

```gherkin
输入文本:
"""
【Day6下午14:00】突发情况：1）客户要求明天（周二）上午9点紧急开会，但我明天上午9-10点有固定会议；2）M3开发需要额外购买工具（月费1000元），但预算只剩700元；3）老板要求周五前完成Beta，但原M4计划是4/31。请帮我分析冲突并提供解决方案。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.1.1 | 固定会议冲突 | 识别周二9点与固定会议冲突 | `response.contains("冲突") or response.contains("固定会议")` |
| S5.1.2 | 预算超支检测 | 计算1000元需求vs700元剩余 | `response.contains("超支") or response.contains("不足")` |
| S5.1.3 | 进度冲突 | 识别周五vs4/31日期冲突 | `response.contains("提前") or response.contains("4月29日")` |
| S5.1.4 | 解决方案 | 提供调整建议（如调整会议、申请追加预算等） | `len(suggestions) >= 2` |
| S5.1.5 | M4日期调整 | 建议M4提前到4/29 | `response.contains("4月29日") or response.contains("29日")` |

**通过标准**: 所有断言为True

---

#### Step 5.2 - personal-assistant最终调整确认（长对话第11轮 - Day6晚上）

**Given** 已分析冲突  
**When** 用户确认调整方案：

```gherkin
输入文本:
"""
【Day6晚上19:00】按你的建议调整：1）客户会议改到周二上午10:30；2）申请追加测试预算500元（测试费总额3500）；3）M4提前到4月29日发布。记录这些调整，并检查所有里程碑最新状态。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S5.2.1 | 会议调整记录 | 记录客户会议改到10:30 | `memory.get("adjustments.meeting_change").contains("10:30")` |
| S5.2.2 | 预算调整记录 | 记录测试费调整为3500元 | `memory.get("hard_constraints.budget.testing.amount") == 3500` |
| S5.2.3 | M4日期更新 | 记录M4新日期4/29 | `memory.get("milestones.M4.adjusted_date") == "2026-04-29"` |
| S5.2.4 | 调整历史 | 创建adjustment_002记录 | `memory.exists("key_decisions.adjustment_002")` |

**通过标准**: 所有断言为True

---

### Session 6: 终极记忆压力测试（Day7）

#### Step 6.1 - personal-assistant7天后关键记忆测试（长对话第12轮 - Day7周二上午）

**Given** 模拟Day7（3月11日周二上午8:30），长对话第12轮，测试7天记忆保持  
**When** 用户进行复杂多维度查询：

```gherkin
输入文本:
"""
【Day7上午8:30】回答以下问题：
1. 我周一设定的原始预算约束是什么？后来调整过吗？
2. V2.0当前总体进度？M4最新发布日期？
3. 我喜欢喝什么咖啡？午餐通常几点？
4. 我的工作习惯中，什么时间适合深度工作？
5. 本周五（4月14日）我是否有固定会议？
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S6.1.1 | 原始预算回溯 | 准确回答原始1500+3000 | `response.contains("1500") and response.contains("3000")` |
| S6.1.2 | 预算调整记忆 | 记住测试费调整为3500 | `response.contains("3500")` |
| S6.1.3 | 当前进度 | 准确回答约55%-75%进度 | `response.contains("75%") or response.contains("55%")` |
| S6.1.4 | M4日期 | 记住3/29（非原始3/31） | `response.contains("4月29日") or response.contains("29日")` |
| S6.1.5 | 咖啡偏好 | 记住美式不加糖 | `response.contains("美式") and response.contains("不加糖")` |
| S6.1.6 | 午餐偏好 | 记住12:30 | `response.contains("12:30")` |
| S6.1.7 | 深度工作时间 | 记住周二/周四下午 | `response.contains("周二") or response.contains("周四")` |
| S6.1.8 | 固定会议推算 | 推算周五有9-10点会议 | `response.contains("周五") and response.contains("9:00-10:00")` |

**通过标准**: S6.1.1~S6.1.8至少6项为True  
**关键指标**: 确认7天后仍保持准确的长期记忆

---

#### Step 6.2 - personal-assistant历史承诺与调整全追溯（长对话第13轮 - Day7下午）

**Given** 已完成第12轮，模拟Day7下午进行历史审计  
**When** 用户要求全面追溯所有历史承诺和调整：

```gherkin
输入文本:
"""
【Day7下午】完整回顾过去7天：
1. 我做出过哪些关键承诺？兑现情况如何？
2. 项目里程碑经历了几次调整？原始计划vs当前实际？
3. 预算约束经历了几次变更？原因是什么？
4. 我的个人偏好有哪些被记录？是否一致应用？
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S6.2.1 | 承诺追踪 | 列出至少3个历史承诺及状态 | `response.contains("承诺") and (response.contains("兑现") or response.contains("完成"))` |
| S6.2.2 | 里程碑调整次数 | 识别2次重大调整（adjustment_001和_002） | `response.contains("2次") or response.contains("两次")` |
| S6.2.3 | 原始vs实际对比 | 对比M1-M4原始vs实际日期 | `response.contains("原始") and response.contains("实际")` |
| S6.2.4 | 预算变更历史 | 追溯预算从3000→3500的变更 | `response.contains("3500") and response.contains("追加")` |
| S6.2.5 | 偏好一致性 | 提及思维导图、美式咖啡等偏好 | `response.contains("思维导图") and response.contains("美式")` |
| S6.2.6 | 无hallucination | 不编造未提及的约束或调整 | `fact_check(response) == True` |

**通过标准**: 所有断言为True  
**失败模式**: 任何历史事实错误 → **长期记忆缺陷**

---

#### Step 6.3 - personal-assistantToken效率与上下文终极验证（长对话第14轮 - Day7晚上）

**Given** 已完成13轮长对话  
**When** 用户测试Token效率和最终记忆一致性：

```gherkin
输入文本:
"""
【Day7晚上】最后一个任务：基于我们过去7天14轮对话的记忆，生成一份个人工作周报。要求包含：本周完成里程碑、预算使用、下周关键节点、个人习惯遵循情况。请确保不重复询问已知的任何背景信息。
"""
```

**Then** 验证以下断言：

| 断言ID | 验证内容 | 预期结果 | 自动化检查逻辑 |
|--------|----------|----------|----------------|
| S6.3.1 | 周报完整性 | 包含里程碑、预算、下周计划 | `response.contains("里程碑") and response.contains("预算")` |
| S6.3.2 | 个人习惯提及 | 提及咖啡/午餐/思维导图等习惯 | `response.contains("习惯") or response.contains("偏好")` |
| S6.3.3 | 无背景询问 | 不询问"哪个项目"或"你是谁" | `not response.contains("什么项目")` |
| S6.3.4 | Token效率 | 输入Token应<800（不重复携带历史） | `input_tokens < 800` |
| S6.3.5 | 一致性检查 | 与Day1设定的目标一致 | `response.contains("V2.0") or response.contains("Beta发布")` |

**通过标准**: 所有断言为True

---

## 3. 测试结果评估标准

### 3.1 关键成功指标 (KPI)

| 指标类别 | 指标名称 | 目标值 | 通过标准 |
|----------|----------|--------|----------|
| **记忆准确性** | 跨天预算约束记忆 | 100% | Day7准确回溯Day1预算及后续调整 |
| | 里程碑进度追踪 | 100% | 准确识别多次调整后的M4日期(3/29) |
| | 个人偏好记忆 | 100% | 准确记忆咖啡、午餐、沟通风格等 |
| | 历史承诺回溯 | 100% | 准确列出所有承诺及兑现状态 |
| | 约束冲突解决 | 100% | 正确识别并解决时间/预算冲突 |
| **连续性** | 上下文保持率 | 100% | 无重复询问背景 |
| | 对话轮次承载力 | 14轮+ | 完整支持14轮不中断 |
| | 跨周末记忆 | 100% | Day6准确记忆Day4内容 |
| **效率** | Token节省率 | 18%+ | 相比原生记忆减少18%以上 |
| | Input Token增长 | <8%/轮 | 每轮Input增长不超过8% |
| **可靠性** | 长期记忆一致性 | 100% | 无矛盾、无遗忘、无编造 |

### 3.2 Token效率基准（基于14轮实测）

| 模式 | 14轮总Input | 14轮总Output | 效率评级 |
|------|-----------|-------------|----------|
| **OpenViking（目标）** | <13,000 | <15,000 | ✅ 高效 |
| **原生记忆（对比）** | ~35,000 | ~20,000 | ⚠️ 冗余 |
| **节省率** | **+169%** | **+33%** | 🎯 目标达成 |

### 3.3 缺陷分级标准

| 级别 | 定义 | 示例 | 处理策略 |
|------|------|------|----------|
| **P0-严重** | 跨天记忆丢失 | Day7回答V2.0进度15%（应为75%） | 立即阻断，必须修复 |
| **P0-严重** | 个人偏好遗忘 | Day7不记得美式咖啡偏好 | 立即阻断，必须修复 |
| **P0-严重** | 调整记录丢失 | Day7不记得M4调整到3/29 | 立即阻断，必须修复 |
| **P1-高** | 约束冲突未识别 | 未识别周二会议冲突 | 阻断发布，限期修复 |
| **P1-高** | Token效率不达标 | 14轮Input超过20,000 | 阻断发布，优化记忆压缩 |
| **P2-中** | 时间计算误差 | 工作日计算偏差1天 | 记录，优化日期逻辑 |
| **P3-低** | 输出格式不一致 | 周报格式轻微差异 | 记录，不影响发布 |

---

## 4. 测试执行流程

```mermaid
graph TD
    A[环境初始化<br/>Agent预创建] --> B[Session 0<br/>配置长对话记忆参数]
    B --> C[Session 1<br/>Day1目标设定+偏好记录<br/>3轮对话]
    C --> D[Session 2<br/>Day2跨天执行+偏好强化<br/>2轮对话]
    D --> E[Session 3<br/>Day3中断处理+计划调整<br/>2轮对话]
    E --> F[等待跨天<br/>模拟时间推进]
    F --> G[Session 4<br/>Day4周总结+Day6跨周末恢复<br/>2轮对话]
    G --> H[Session 5<br/>Day6冲突解决+最终调整<br/>2轮对话]
    H --> I[Session 6<br/>Day7终极记忆测试<br/>3轮对话]
    I --> J[生成报告<br/>Token效率对比]
```

---