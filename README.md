# OpenClaw 测试套件使用说明

**文档版本**: v8.0 (动态Agent配置 & Online/Offline测试手册模式 & 时间线动态管理 & Workspace分层管理 & 多Gateway实例 & 离线断言版)  
**更新日期**: 2026-03-31 
---

## 🎯 功能概述

本测试套件提供了**完全自动化**的OpenClaw测试执行和交互记录功能，在 v7.0 基础上**新增动态 Agent 配置支持**，实现测试用例与测试代码完全解耦：

1. **🧪 动态 Agent 配置**（v8.0 新增）：
   - 自动从测试手册的 "### 1.1 环境配置" 章节提取 `Agent_Pool` 和 `Test_User`
   - 支持多种命名格式：驼峰命名（CreativeAgent）和连字符命名（creative-agent）
   - 智能关键词匹配，自动识别测试步骤的目标 Agent
2. **📖 Online/Offline 双模式**（v7.0 新增）：
   - **Online模式**：需要技能安装和网络连接，使用 `test_cases/online/` 目录下的测试手册
   - **Offline模式**：无需技能和网络，使用本地知识库 `test_cases/test_data/`，配合 `test_cases/offline/` 目录下的测试手册
3. **⏰ 时间线动态管理**（v6.0 新增）：动态日期系统，自动替换测试手册中的固定日期为相对于基准日期的动态日期，解决时间线不一致问题
4. **🗂️ Workspace分层管理**：支持静态（调试）和动态（CI）两种 workspace 模式，实现测试完全隔离
5. **🖥️ 多Gateway实例支持**：通过 `--profile` 参数支持同时测试多个隔离的 Gateway 实例（如 main/rescue）
6. **🤖 自动断言判断**：支持**实时LLM判断**和**离线批量判断**两种模式
7. **📊 自动化测试执行**：自动执行测试步骤，无需手动复制粘贴
8. **📝 自动保存交互记录**：自动生成 Markdown 格式的对话记录文件
9. **📈 自动统计Token和Cache**：自动收集 token 使用和 cache 命中统计
10. **🔗 跨Agent通信测试**：真实执行跨Agent步骤，验证实时同步性能

---

## 🕰️ 时间线动态管理功能

### 问题分析

**原始问题**：
- CASE_001 等测试用例中日期是固定的（如 2026-03-01）
- 但实际测试时是在不同日期（如 3 月 20 日）
- multi-search-engine 等技能返回真实时间，导致时间线不一致

**解决方案**：
- 引入**基准日期（Base Date）**概念：所有日期相对于基准日期计算
- 测试运行时自动替换所有日期，确保时间线一致性
- 向后兼容：支持原有测试用例无需修改即可使用

### 快速使用

```bash
# 使用当前日期作为基准日期（默认）
python3 test_runner.py --case 001 --mode openviking --auto

# 指定基准日期（模拟特定历史场景）
python3 test_runner.py --case 001 --mode openviking --auto --base-date 2026-03-01

# 仅预览时间线替换效果
python3 test_runner.py --case 001 --timeline-preview --base-date 2026-03-20
```

### 时间线替换规则

| 原始内容 | 替换逻辑 | 示例（base-date=2026-03-20） |
|---------|---------|---------------------------|
| `2026-03-01` | 基准日期 + 0 天 | `2026-03-20` |
| `2026-03-02` | 基准日期 + 1 天 | `2026-03-21` |
| `3月1日` | 基准日期的月日 | `3月20日` |
| `周一` | 根据基准日期推算星期 | `周五`（如果 3月20日是周五） |

### 独立时间线工具

```bash
# 预览特定用例的时间线（Online模式，默认）
python3 timeline_manager.py --preview --case 001 --base-date 2026-03-20 --test-mode online

# 预览特定用例的时间线（Offline模式）
python3 timeline_manager.py --preview --case 001 --base-date 2026-03-20 --test-mode offline

# 生成替换后的测试手册（Online模式）
python3 timeline_manager.py --generate --case 001 --base-date 2026-03-20 --output temp/ --test-mode online

# 生成替换后的测试手册（Offline模式）
python3 timeline_manager.py --generate --case 001 --base-date 2026-03-20 --output temp/ --test-mode offline

# 批量预览所有用例（Online模式）
python3 timeline_manager.py --preview-all --base-date 2026-03-20 --test-mode online

# 批量预览所有用例（Offline模式）
python3 timeline_manager.py --preview-all --base-date 2026-03-20 --test-mode offline
```

---

## 📁 文件结构

```
~/.openclaw/workspace/test_suites/
├── test_runner.py                      # 核心测试执行工具（支持--test-mode、--base-date、--profile、--workspace-mode）
├── timeline_manager.py                # ⭐v6.0新增：时间线管理模块
├── offline_assertion_runner.py        # 离线LLM断言判断工具
├── cleanup_environment.sh               # 环境清理脚本
├── README.md                            # 本文档
├── test_cases/                          # 测试用例目录（v7.0重构）
│   ├── online/                          # 🌐 Online模式测试手册（需要技能+联网）
│   │   ├── CASE_001.md
│   │   ├── CASE_002.md
│   │   ├── CASE_003.md
│   │   ├── CASE_004.md
│   │   └── CASE_005.md
│   ├── offline/                         # 🔌 Offline模式测试手册（无技能+无联网）
│   │   ├── CASE_001_offline.md
│   │   ├── CASE_002_offline.md
│   │   ├── CASE_003_offline.md
│   │   ├── CASE_004_offline.md
│   │   └── CASE_005_offline.md
│   └── test_data/                       # 📦 Offline模式本地知识库
│       ├── content_library.json          # CASE_001 - AI内容策展数据
│       ├── creative_library.json         # CASE_002 - 创意内容工坊数据
│       ├── personal_assistant_data.json  # CASE_003 - 个人助理数据
│       ├── trading_data.json             # CASE_004 - 量化交易数据
│       └── research_library.json         # CASE_005 - 研究学习数据
├── test_workspaces/                     # 测试隔离区（Workspace分层管理）
│   ├── CASE_001_001/                    # 静态模式：固定环境
│   │   ├── content-agent/
│   │   └── analytics-agent/
│   ├── CASE_001_20260317_152145_a1b2/   # 动态模式：时间戳隔离
│   │   ├── content-agent/
│   │   └── analytics-agent/
│   └── latest/                          # 软链接（快速访问）
├── conversations/                        # User与Agent的交互记录
│   ├── baseline/                        # Baseline模式记录
│   └── openviking/                     # OpenViking模式记录
├── results/                             # 测试报告（JSON格式）
│   └── CASE_001_baseline_main_auto_*.json
└── assertion_reports/                   # 离线断言判断报告
    ├── CASE_001_baseline_assertion_report.md
    └── CASE_001_baseline_assertions.csv
```

### 📖 两种测试手册模式对比

| 特性 | Online 模式 | Offline 模式 |
|------|------------|-------------|
| **测试手册路径** | `test_cases/online/CASE_XXX.md` | `test_cases/offline/CASE_XXX_offline.md` |
| **数据来源** | 实时网络 | `test_cases/test_data/*.json` |
| **技能依赖** | ✅ 需要安装 | ❌ 不需要 |
| **网络需求** | ✅ 需要联网 | ❌ 不需要 |
| **适用场景** | 真实验收测试 | 快速回归/离线环境 |
| **参数** | `--test-mode online` | `--test-mode offline` |

---

## 🚀 快速开始

### 测前准备

**Online模式**：在开始之前请根据 `test_cases/online/` 目录下的各CASE执行手册中安装skills的命令用全局方式安装skill。

**Offline模式**：无需准备，直接使用 `test_cases/test_data/` 下的本地知识库。

### 方式1：Online模式 - 完整测试（⭐推荐）

```bash
cd /root/.openclaw/workspace/test_suites

# 使用Online模式（需要技能+联网，默认）
python3 test_runner.py --case 001 --mode openviking --auto --test-mode online

# 结合所有功能：Online模式 + 时间线 + Workspace + LLM判断
python3 test_runner.py --case 001 --mode openviking --auto \
    --test-mode online \
    --base-date 2026-03-01 \
    --workspace-mode dynamic \
    --workspace-cleanup \
    --judge \
    --profile main
```

### 方式2：Offline模式 - 快速测试（无技能/无联网）

```bash
cd /root/.openclaw/workspace/test_suites

# 使用Offline模式（无技能+无联网，使用本地知识库）
python3 test_runner.py --case 001 --mode openviking --auto --test-mode offline

# Offline模式 + 时间线 + Workspace
python3 test_runner.py --case 001 --mode openviking --auto \
    --test-mode offline \
    --base-date 2026-03-01 \
    --workspace-mode dynamic \
    --workspace-cleanup
```

### 方式3：带时间线管理的完整测试（⭐v6.0 推荐）

```bash
cd /root/.openclaw/workspace/test_suites

# 使用当前日期作为基准，自动替换所有日期（Online模式）
python3 test_runner.py --case 001 --mode openviking --auto --test-mode online

# 指定基准日期（模拟3月1日场景，即使今天是3月20日）
python3 test_runner.py --case 001 --mode openviking --auto --test-mode online --base-date 2026-03-01

# 结合所有功能：Online模式 + 时间线 + Workspace + LLM判断
python3 test_runner.py --case 001 --mode openviking --auto \
    --test-mode online \
    --base-date 2026-03-01 \
    --workspace-mode dynamic \
    --workspace-cleanup \
    --judge \
    --profile main
```

### 方式4：单个测试用例（基础模式）

```bash
# Online模式 - Baseline模式自动化测试（默认Gateway，动态Workspace）
python3 test_runner.py --case 001 --mode baseline --auto --test-mode online

# Offline模式 - 快速测试
python3 test_runner.py --case 001 --mode baseline --auto --test-mode offline

# 指定Profile（使用特定的Gateway实例，如rescue）
python3 test_runner.py --case 001 --mode baseline --auto --test-mode online --profile rescue
```

### 方式3：带Workspace管理的测试

```bash
# 动态模式（CI推荐）- 自动生成时间戳workspace，自动清理旧版本
python3 test_runner.py --case 001 --mode openviking --auto \
    --workspace-mode dynamic \
    --workspace-base ./test_workspaces \
    --workspace-cleanup \
    --workspace-keep 5

# 静态模式（调试推荐）- 使用固定编号workspace，便于复现问题
python3 test_runner.py --case 001 --mode openviking --auto \
    --workspace-mode static \
    --workspace-base ./test_workspaces
```

### 方式4：带LLM自动断言判断的完整测试

```bash
# 使用默认模型(gpt-4o-mini)进行自动断言判断 + 动态Workspace
python3 test_runner.py --case 001 --mode openviking --auto --judge \
    --workspace-mode dynamic \
    --workspace-cleanup

# 使用豆包模型进行自动断言判断（结合时间线）
python3 test_runner.py --case 001 --mode openviking --auto --judge \
    --judge-model doubao-seed-2-0-pro-260215 \
    --judge-base-url https://ark.cn-beijing.volces.com/api/v3 \
    --judge-token $ARK_API_KEY \
    --base-date 2026-03-01 \
    --workspace-mode dynamic
```

### 方式5：完整对比测试流程（含多Gateway、时间线和Workspace）

```bash
cd /root/.openclaw/workspace/test_suites/CASE_001_005_Batch_Test

# 1. 环境清理
./cleanup_environment.sh

# 2. 测试 Main Gateway（端口18789，默认）- 使用统一基准日期
openclaw --profile main gateway restart
sleep 3
python3 test_runner.py --all --mode openviking --auto --judge --profile main \
    --base-date 2026-03-01 \
    --workspace-mode dynamic \
    --workspace-cleanup \
    --workspace-keep 3

# 3. 测试 Rescue Gateway（端口19001，隔离实例）
openclaw --profile rescue gateway restart
sleep 3
python3 test_runner.py --all --mode openviking --auto --judge --profile rescue \
    --base-date 2026-03-01 \
    --workspace-mode dynamic \
    --workspace-cleanup \
    --workspace-keep 3

# 4. 查看结果（包含profile标识、时间线信息和workspace信息）
ls -lt conversations/openviking/CASE_*_main_*.md | head -5
ls -lt test_workspaces/latest/  # 查看最新软链接
```

### 方式6：离线断言判断（测试后批量判断）

```bash
# 1. 先执行测试（关闭实时判断，仅收集数据，可结合时间线）
python3 test_runner.py --case 001 --mode baseline --auto --profile main \
    --base-date 2026-03-01 \
    --workspace-mode dynamic

# 2. 离线批量断言判断（使用更强模型）
python3 offline_assertion_runner.py \
    --input results/CASE_001_baseline_main_auto_*.json \
    --output ./assertion_reports \
    --model gpt-4o \
    --format all

# 3. 增量判断（只判断失败的断言，节省成本）
python3 offline_assertion_runner.py \
    --input results/CASE_001_baseline_main_auto_*.json \
    --incremental \
    --model gpt-4o-mini
```

---

## 🗂️ Workspace 分层管理详解

### 功能概述

支持通过 `--workspace-base` 和 `--workspace-mode` 参数实现测试完全隔离，避免不同测试用例之间的数据污染。

### 两种工作模式

| 模式 | 说明 | 适用场景 | 目录命名 |
|------|------|----------|----------|
| **static** | 固定编号 | 本地调试、问题复现 | `CASE_001_001`, `CASE_001_002`... |
| **dynamic** | 时间戳+UUID | CI/CD自动化测试 | `CASE_001_20260317_152145_a1b2` |

### 使用示例

```bash
# 调试模式（静态）- 复现问题
python3 test_runner.py --case 001 --mode openviking --auto \
    --workspace-mode static \
    --workspace-base ./test_workspaces

# CI模式（动态）- 完全隔离，结合时间线管理
python3 test_runner.py --case 001 --mode openviking --auto \
    --base-date 2026-03-01 \
    --workspace-mode dynamic \
    --workspace-cleanup \
    --workspace-keep 3

# 查看最新测试结果
ls test_workspaces/latest/CASE_001/  # 通过软链接快速访问
```

### 核心特性

1. **自动路径注入**：测试手册中的 `--workspace ~/.openclaw/workspace-content` 会被自动替换为实际路径
2. **软链接管理**：`latest/CASE_001` 始终指向最新的测试目录
3. **自动清理**：`--workspace-cleanup` 可自动保留最近 N 个 workspace，删除旧版本
4. **环境隔离**：每个 Agent 有独立的 `.env` 文件和环境变量

---

## 🖥️ 多 Gateway 实例支持（--profile）

### 功能概述

支持通过 `--profile` 参数指定 OpenClaw Gateway 实例，实现：
- **环境隔离**：main（生产）和 rescue（救援/调试）实例完全隔离
- **独立端口**：每个 profile 使用独立的端口和状态目录
- **并发测试**：可同时测试多个 Gateway 配置

### 使用示例

```bash
# 使用 main profile（默认）
python3 test_runner.py --case 001 --mode baseline --auto --profile main \
    --base-date 2026-03-01 \
    --workspace-mode dynamic

# 使用 rescue profile（隔离实例）
python3 test_runner.py --case 001 --mode baseline --auto --profile rescue \
    --base-date 2026-03-01 \
    --workspace-mode dynamic

# 批量测试所有用例并指定 profile
python3 test_runner.py --all --mode openviking --auto --judge --profile rescue \
    --base-date 2026-03-01
```

### Profile 参数的作用

当指定 `--profile <name>` 时，test_runner 会自动：

1. **Agent 创建命令**：`openclaw agents add` → `openclaw --profile <name> agents add`
2. **Agent 交互命令**：`openclaw agent --message` → `openclaw --profile <name> agent --message`
3. **Skill 安装命令**：`openclaw skills install` → `openclaw --profile <name> skills install`
4. **输出文件标识**：结果文件自动包含 profile 名称（如 `CASE_001_baseline_main_auto_*.md`）

---

## 🤖 LLM自动断言判断功能

### 两种判断模式

| 模式 | 命令 | 适用场景 | 特点 |
|------|------|---------|------|
| **实时判断** | `--judge` | 网络稳定，快速反馈 | 边执行边判断，立即看到结果 |
| **离线判断** | `offline_assertion_runner.py` | 网络不稳定/后续复核 | 测试完成后批量判断，支持增量处理 |

### 实时判断（test_runner.py）

```bash
# 基础用法（结合时间线和Workspace）
python3 test_runner.py --case 001 --mode openviking --auto --judge \
    --base-date 2026-03-01 \
    --workspace-mode dynamic

# 指定模型和参数
python3 test_runner.py --case 001 --mode openviking --auto --judge \
    --judge-model gpt-4o \
    --judge-base-url https://api.openai.com/v1 \
    --judge-token $OPENAI_API_KEY
```

### 离线判断（offline_assertion_runner.py）

**适用场景**：
- 测试执行时网络不稳定，无法实时调用 LLM
- 需要使用更强的模型（如 GPT-4o）对失败的断言进行复核
- 历史测试数据的重新评估和审计
- 节省成本：先快速执行测试，后续选择性判断关键步骤

**核心特性**：
- **智能缓存**：基于断言内容+响应哈希的缓存，避免重复付费
- **增量处理**：只判断之前失败的断言或新增步骤
- **并发控制**：支持 `--max-concurrent` 限制 API 调用频率
- **多格式报告**：Markdown（人工阅读）、JSON（系统集成）、CSV（Excel分析）

**使用示例**：

```bash
# 基础用法：对单个结果文件进行判断
python3 offline_assertion_runner.py \
    --input results/CASE_001_baseline_main_auto_20260317_120000.json \
    --output ./assertion_reports

# 增量模式：只判断失败的断言（节省API成本）
python3 offline_assertion_runner.py \
    --input results/CASE_001.json \
    --incremental

# 使用GPT-4o严格复核
python3 offline_assertion_runner.py \
    --input results/CASE_001.json \
    --model gpt-4o \
    --confidence-threshold 0.8
```

---

## 📋 测试用例列表

```bash
python3 test_runner.py --list
```

输出：
```bash
📋 可用的测试案例:
============================================================

CASE_001: AI内容策展
  用户: 李明
  Agents: main, content-agent, analytics-agent
  场景: 跨天记忆一致性、多Agent实时同步、Token效率
  🕰️ 时间线: 5天, 基准偏移0天

CASE_002: 创意内容工坊
  用户: 林小夏
  Agents: main, creative-agent, asset-agent
  场景: 跨Agent灵感同步、文案版本链完整性、Token节省
  🕰️ 时间线: 5天, 基准偏移0天

CASE_003: 长对话记忆与目标管理
  用户: 张明
  Agents: main, personal-assistant
  场景: 长对话记忆保持、跨天上下文连续性、个人目标追踪、历史承诺一致性

CASE_004: 量化交易执行
  用户: 王交易
  Agents: main, strategy-agent, trade-agent, risk-agent, report-agent
  场景: 策略版本锁定原子性、并发一致性、止损位记忆准确率

CASE_005: 研究与学习
  用户: 陈研究
  Agents: main, research-agent, alert-agent
  场景: 概念记忆留存、知识迁移准确率、研究连续性

可用的测试模式:
  - baseline: 原生 OpenClaw 记忆模式
  - openviking: OpenViking 记忆插件模式

执行选项:
  --auto: 自动执行测试（推荐）
  --judge: 启用LLM自动断言判断（实时）
  --profile: 指定OpenClaw Gateway实例（如: main, rescue）
  --base-date: 指定时间线基准日期（如: 2026-03-01）
  --timeline-preview: 预览时间线替换效果
  --workspace-mode: Workspace模式（static/dynamic）
  --workspace-cleanup: 测试后清理旧workspace
```

---

## 🧪 动态 Agent 配置功能详解

### 功能概述

v8.0 新增**动态 Agent 配置**功能，实现测试用例与测试代码的完全解耦：

1. **自动提取配置**：从测试手册的 "### 1.1 环境配置" 章节提取环境信息
2. **智能名称转换**：支持驼峰命名（CreativeAgent）和连字符命名（creative-agent）自动转换
3. **动态关键词匹配**：根据配置的 Agent 列表自动生成关键词，识别测试步骤的目标 Agent
4. **测试工具**：提供 `test_agent_matching.py` 用于验证配置提取和匹配逻辑

### 测试手册配置格式

测试手册的 "### 1.1 环境配置" 章节应包含以下内容：

```markdown
### 1.1 环境配置

```yaml
Test_User: 林小夏 (ID: user_20260301_001)
Agent_Pool: [CreativeAgent, AssetAgent]
```
```

**配置说明**：
- `Test_User`：测试用户姓名（支持可选的 ID 后缀）
- `Agent_Pool`：Agent 列表，支持驼峰命名或连字符命名

### 动态 Agent 配置测试工具

使用 `test_agent_matching.py` 验证配置提取和匹配逻辑：

```bash
# 运行 Agent 匹配功能测试
python3 test_agent_matching.py
```

**测试内容**：
1. **名称规范化**：验证驼峰命名到连字符命名的转换
2. **环境配置提取**：验证从 Online/Offline 测试手册中提取 `Test_User` 和 `Agent_Pool`
3. **关键词构建**：验证动态生成的 Agent 关键词
4. **步骤提取和匹配**：验证测试步骤的目标 Agent 识别

### 使用示例

```bash
# 1. 查看测试用例（会显示 Online/Offline 模式的动态配置）
python3 test_runner.py --list

# 2. 运行测试（自动使用动态配置）
python3 test_runner.py --case 002 --mode openviking --auto --test-mode online

# 3. 验证 Offline 模式配置
python3 test_runner.py --case 002 --mode openviking --auto --test-mode offline

# 4. 调试 Agent 匹配逻辑
python3 test_agent_matching.py
```

---

## 🔧 命令行参数详解

### test_runner.py 参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `--case` | 测试用例ID (001-005) | `--case 001` |
| `--mode` | 测试模式 (baseline或openviking) | `--mode openviking` |
| `--all` | 执行所有测试用例 | `--all` |
| `--auto` | 自动执行测试（推荐） | `--auto` |
| `--profile` | 指定OpenClaw Gateway实例 | `--profile rescue` |

### 📖 测试手册模式参数（v7.0 新增）

| 参数 | 说明 | 默认值 | 示例 |
|------|------|--------|------|
| `--test-mode` | 测试手册模式 (online/offline) | `online` | `--test-mode offline` |

**Online 模式** (`--test-mode online`，默认)：
- 使用 `test_cases/online/CASE_XXX.md` 测试手册
- 需要安装技能和网络连接
- 适用于真实验收测试

**Offline 模式** (`--test-mode offline`)：
- 使用 `test_cases/offline/CASE_XXX_offline.md` 测试手册
- 无需技能和网络，使用 `test_cases/test_data/` 本地知识库
- 适用于快速回归测试和离线环境

### ⏰ 时间线管理参数（v6.0 新增）

| 参数 | 说明 | 默认值 | 示例 |
|------|------|--------|------|
| `--base-date` | 基准日期 (YYYY-MM-DD) | 今天 | `--base-date 2026-03-01` |
| `--timeline-preview` | 仅预览时间线替换，不执行测试 | 禁用 | `--timeline-preview` |
| `--no-timeline` | 禁用时间线管理功能 | 禁用 | `--no-timeline` |

### 🗂️ Workspace管理参数

| 参数 | 说明 | 默认值 | 示例 |
|------|------|--------|------|
| `--workspace-base` | 测试隔离区根目录 | `./test_workspaces` | `--workspace-base ./test_workspaces` |
| `--workspace-mode` | Workspace模式 | `dynamic` | `--workspace-mode static` |
| `--workspace-cleanup` | 测试后清理旧workspace | 禁用 | `--workspace-cleanup` |
| `--workspace-keep` | 保留最近N个workspace | `5` | `--workspace-keep 3` |

### 🤖 LLM实时判断参数

| 参数 | 说明 | 默认值 | 示例 |
|------|------|--------|------|
| `--judge` | 启用LLM实时断言判断 | 禁用 | `--judge` |
| `--judge-model` | LLM模型名称 | gpt-4o-mini | `--judge-model gpt-4o` |
| `--judge-base-url` | LLM API基础URL | OPENAI_BASE_URL | `--judge-base-url https://ark.cn-beijing.volces.com/api/v3` |
| `--judge-token` | LLM API密钥 | OPENAI_API_KEY | `--judge-token sk-...` |

### 📝 离线断言判断参数（offline_assertion_runner.py）

| 参数 | 说明 | 默认值 | 示例 |
|------|------|--------|------|
| `--input` | 输入的测试结果JSON文件路径，支持通配符 | 必填 | `--input results/*.json` |
| `--output` | 输出报告目录 | `./assertion_reports` | `--output ./reports` |
| `--format` | 输出格式 (markdown/json/csv/all) | `all` | `--format markdown` |
| `--model` | LLM模型名称 | gpt-4o-mini | `--model gpt-4o` |
| `--confidence-threshold` | 置信度阈值 | 0.7 | `--confidence-threshold 0.8` |
| `--max-concurrent` | 最大并发判断数 | 5 | `--max-concurrent 3` |
| `--incremental` | 增量模式：只判断失败的断言 | - | `--incremental` |
| `--only-failed-steps` | 只处理执行时失败的步骤 | - | `--only-failed-steps` |
| `--api-key` | LLM API密钥 | OPENAI_API_KEY | `--api-key sk-...` |
| `--base-url` | LLM API基础URL | OPENAI_BASE_URL | `--base-url https://...` |

---

## 🔧 记忆命名空间初始化功能

### 概述

测试自动化框架支持**自动初始化记忆命名空间规范**，确保 Agent 在测试执行时严格遵循测试用例文档中定义的 `MEMORY_SCHEMA`。

### 功能特性

1. **自动提取**: 从测试手册的 `### 1.2 记忆命名空间规范` 章节提取 MEMORY_SCHEMA
2. **智能识别**: 支持多种变量名（`MEMORY_SCHEMA`、`RESEARCH_MEMORY_SCHEMA` 等）
3. **Agent 初始化**: 在测试开始前向所有 Agent 发送初始化消息
4. **Profile 感知**: 初始化命令自动携带 `--profile` 参数
5. **Workspace 感知**: 自动注入实际 workspace 路径到 Agent 创建命令
6. **⏰ 时间线感知**: v6.0 支持自动将命名空间中的日期替换为基准日期

### 使用示例

```bash
# 执行测试（自动初始化记忆命名空间、Workspace和时间线）
python3 test_runner.py --case 002 --mode openviking --auto \
    --profile main \
    --base-date 2026-03-01 \
    --workspace-mode dynamic

# 执行过程示例:
🔍 提取记忆命名空间规范...
✅ 成功提取 CASE_002 的 MEMORY_SCHEMA

⏰ 时间线配置: base_date=2026-03-01, offset=0
📁 Workspace模式: dynamic
✅ Workspace初始化: ./test_workspaces/CASE_002_20260317_152145_a1b2
🔗 更新软链接: latest/CASE_002 -> ../CASE_002_20260317_152145_a1b2

📋 提取到 12 个测试步骤

============================================================
🔧 初始化记忆命名空间规范 [Profile: main, BaseDate: 2026-03-01]
============================================================

🔧 初始化 creative-agent 的记忆命名空间规范...
📝 注入workspace: creative-agent -> ./test_workspaces/CASE_002_20260317_152145_a1b2/creative-agent
⏰ 替换时间线日期: 2026-03-01 -> 2026-03-01
✅ creative-agent 记忆命名空间初始化成功
```

---

## 📊 输出文件说明

### 1. 对话记录文件（Markdown）

**位置**: `conversations/[mode]/CASE_[XXX]_[mode]_[profile]_auto_[timestamp].md`

**命名规则**（v6.0 综合标识）:
- 带 `--profile main --base-date 2026-03-01`: `CASE_001_baseline_main_20260301_auto_20260321_120000.md`
- 带 `--workspace-mode dynamic`: 包含 workspace 时间戳标识
- 不带 `--profile`: `CASE_001_baseline_auto_20260317_120000.md`

**内容包含**:
- 完整的用户输入和 Agent 响应
- **时间线信息**：基准日期和替换映射表
- **LLM断言判断结果**（如启用实时判断）
- **Workspace路径信息**（实际使用的 workspace 目录）
- **Profile 标识**（如使用）
- 自动填充的验证结果
- 自动统计的 Token 和 Cache 数据

### 2. 测试报告文件（JSON）

**位置**: `results/CASE_[XXX]_[mode]_[profile]_results_[timestamp].json`

**内容包含**:
```json
{
  "case_id": "002",
  "case_name": "创意内容工坊",
  "mode": "openviking",
  "profile": "main",
  "base_date": "2026-03-01",
  "timeline_enabled": true,
  "date_mapping": {
    "2026-03-01": "2026-03-20",
    "2026-03-02": "2026-03-21",
    "周一": "周五"
  },
  "workspace_mode": "dynamic",
  "workspace_info": {
    "base": "./test_workspaces",
    "current": "./test_workspaces/CASE_002_20260317_152145_a1b2",
    "agents": {
      "creative-agent": "./test_workspaces/CASE_002_20260317_152145_a1b2/creative-agent",
      "asset-agent": "./test_workspaces/CASE_002_20260317_152145_a1b2/asset-agent"
    }
  },
  "timestamp": "20260317_120000",
  "summary": {
    "total": 12,
    "success": 11,
    "failed": 0,
    "pass_rate": 91.67,
    "llm_judgment": {
      "enabled": true,
      "total_assertions": 36,
      "passed_assertions": 32,
      "failed_assertions": 4
    }
  }
}
```

### 3. 离线断言报告

**位置**: `assertion_reports/CASE_[XXX]_[mode]_assertion_report.md`

**内容包含**:
- 详细的断言判断表格
- 失败的断言详情（可折叠）
- 每个断言的置信度和推理过程
- 提取的证据文本片段

---

## 📈 测试结果评估

### 关键指标

| 指标类别 | 指标名称 | 目标值 | 说明 |
|----------|----------|--------|------|
| **⏰ 时间线一致性** | 日期替换准确率 | 100% | 所有固定日期正确替换为动态日期 |
| | 时间线逻辑一致性 | 100% | Session 顺序、星期计算正确 |
| **功能正确性** | 跨天一致性 | 100% | 跨天记忆保持准确性 |
| | 断言通过率 | ≥90% | LLM判断的断言通过比例 |
| **性能** | Agent同步延迟 | <100ms | 跨Agent实时同步延迟 |
| | LLM判断延迟 | <2000ms | 单个步骤的断言判断耗时 |
| **效率** | Token节省率 | ≥70% | 相比Baseline的Token节省 |
| | Cache命中率 | - | Cache读/写统计 |

### Workspace管理指标

| 指标 | 说明 | 目标值 |
|------|------|--------|
| **隔离性** | Workspace隔离度 | 每个测试用例独立目录 |
| **可追溯性** | 时间戳命名 | 精确到秒+UUID后缀 |
| **存储效率** | 自动清理 | 保留N个历史版本 |
| **快速访问** | 软链接可用性 | latest/目录实时更新 |

### 多Gateway实例测试指标

| 指标 | 说明 |
|------|------|
| Profile 隔离性 | 不同 Profile 的 Agent 和记忆数据完全隔离 |
| 并发执行能力 | 支持同时测试 main 和 rescue 实例 |
| 端口冲突检测 | 自动验证 Gateway 端口不冲突 |

---

## 💡 最佳实践

### 1. 时间线调试工作流（v6.0 新增）

```bash
# 步骤1：预览时间线替换效果
python3 test_runner.py --case 001 --mode openviking --timeline-preview --base-date 2026-03-20

# 步骤2：检查替换后的日期映射
# 查看输出的日期映射表，确认星期计算正确

# 步骤3：执行测试（使用确认后的基准日期）
python3 test_runner.py --case 001 --mode openviking --auto --base-date 2026-03-20

# 步骤4：验证输出文件中的日期是否正确替换
cat conversations/openviking/CASE_001*.md | grep -E "2026-03-2[0-9]"
```

### 2. 本地调试工作流（静态Workspace + 时间线）

```bash
# 使用静态模式固定环境，同时指定基准日期确保时间线一致
python3 test_runner.py --case 001 --mode openviking --auto \
    --base-date 2026-03-01 \
    --workspace-mode static \
    --workspace-base ./test_workspaces

# 查看固定环境的Agent数据（时间线已替换）
cd test_workspaces/CASE_001_001/content-agent/
ls -la  # 查看持久化数据，日期应为基准日期

# 手动调试特定Agent（使用相同profile和workspace）
openclaw --profile main agent --agent content-agent --message "检查记忆状态"
```

### 3. CI/CD自动化测试（动态Workspace + 自动时间线）

```bash
#!/bin/bash
# ci_test.sh - CI流水线脚本（v6.0最佳实践）

set -e

# 使用当前日期作为基准，确保与技能返回的真实时间一致
BASE_DATE=$(date +%Y-%m-%d)

# 测试所有用例，动态隔离，自动清理
for case_id in 001 002 003 004 005; do
    echo "Testing CASE_${case_id} with base_date=${BASE_DATE}..."
    python3 test_runner.py --case ${case_id} --mode openviking --auto \
        --base-date ${BASE_DATE} \
        --workspace-mode dynamic \
        --workspace-base ./test_workspaces \
        --workspace-cleanup \
        --workspace-keep 10 \
        --judge \
        --judge-model gpt-4o-mini
done

# 收集所有测试结果生成汇总报告
python3 generate_summary_report.py --input "./test_workspaces/latest/"
```

### 4. 回归测试（固定历史场景）

```bash
# 模拟3月1日的场景（即使今天是3月20日）
# 适用于回归特定版本的场景或复现历史bug
python3 test_runner.py --case 001 --mode openviking --auto \
    --base-date 2026-03-01 \
    --workspace-mode dynamic \
    --judge

# 对比不同基准日期的结果（测试时间线鲁棒性）
python3 test_runner.py --case 001 --mode openviking --auto --base-date 2026-03-01
python3 test_runner.py --case 001 --mode openviking --auto --base-date 2026-03-15
```

### 5. 多Gateway实例 + 时间线一致性测试

```bash
# 确保两个Gateway实例使用相同的时间线基准
BASE_DATE="2026-03-01"

# 终端1：测试 Main Gateway
python3 test_runner.py --case 001 --mode openviking --auto --judge --profile main \
    --base-date ${BASE_DATE} \
    --workspace-mode dynamic

# 终端2：测试 Rescue Gateway（相同时间线）
python3 test_runner.py --case 001 --mode openviking --auto --judge --profile rescue \
    --base-date ${BASE_DATE} \
    --workspace-mode dynamic

# 对比两个实例的结果（应只有profile差异，没有时间线差异）
diff conversations/openviking/CASE_001*main*.md conversations/openviking/CASE_001*rescue*.md
```

### 6. 成本优化策略

| 策略 | 命令 | 预估成本节省 |
|------|------|-------------|
| **轻量模型实时+强模型复核** | test_runner用gpt-4o-mini，offline用gpt-4o | 50-70% |
| **增量判断** | `--incremental` | 重复测试节省80%+ |
| **只关注失败** | `--only-failed-steps` | 根据通过率节省30-70% |
| **动态Workspace清理** | `--workspace-cleanup --workspace-keep 3` | 节省存储成本 |
| **时间线复用** | 批量测试使用相同 `--base-date` | 避免时间计算开销 |

---

## ⚠️ 注意事项

1. **⏰ 时间线配置要求**:
   - 使用 `--base-date` 确保测试手册中的日期与实际执行日期对齐
   - 测试手册中需要有明确的日期模式（YYYY-MM-DD 或 M月D日）
   - 多语言支持：中文日期（3月1日、周一）、英文日期（March 1st, Monday）
   - **向后兼容**：无时间线配置的测试用例仍可正常运行

2. **🗂️ Workspace 注意事项**:
   - **静态模式**：适合调试，但注意多个测试会复用同一目录，可能产生数据污染
   - **动态模式**：适合CI，但会生成较多目录，建议配合 `--workspace-cleanup` 使用
   - **磁盘空间**：每个workspace可能占用数MB到数十MB，定期清理或限制保留数量

3. **🖥️ Profile 配置要求**:
   - 使用 `--profile` 前确保该 profile 的 Gateway 已正确配置和启动
   - 不同 Profile 的端口必须不同（至少间隔20个端口）
   - 检查：`openclaw --profile <name> status`

4. **🤖 LLM判断依赖**:
   - 实时判断需要稳定的网络连接
   - 离线判断需要 `pip install openai`（与 test_runner 相同）
   - 确保 API 密钥有 sufficient quota
   - 大量判断时注意速率限制（使用 `--max-concurrent` 控制）

5. **📁 文件命名兼容性**:
   - 使用 `--profile` 后，文件名会包含 profile 标识
   - 使用 `--base-date` 后，文件名可能包含日期信息（取决于实现）
   - 使用 `--workspace-mode dynamic` 后，文件名会包含 workspace 时间戳
   - 离线断言工具会自动识别这些文件

6. **⚡ 并发测试限制**:
   - 虽然支持多 Profile 并发测试，但需注意：
   - 系统资源（CPU/内存）是否足够
   - LLM API 的并发限制
   - 磁盘IO（多个workspace同时写入）

---

## 🔍 故障排查

### 问题1: 时间线日期替换不正确

**症状**: 测试输出中仍显示原始日期（如 2026-03-01）而非替换后的日期

**解决**:
```bash
# 使用预览模式检查替换映射
python3 test_runner.py --case 001 --timeline-preview --base-date 2026-03-20

# 手动检查替换逻辑
python3 timeline_manager.py --preview --case 001 --base-date 2026-03-20

# 确认测试手册中有可识别的日期格式
grep -E "2026-03-0[1-5]|3月[1-5]日" test_cases/CASE_001.md
```

### 问题2: 星期几计算错误

**症状**: "周一"被替换为错误的星期

**解决**:
```bash
# 检查基准日期是星期几
date -d "2026-03-20" "+%A"
date -d "2026-03-20" "+%u"  # 1=周一, 7=周日

# 确认 timeline_manager 的星期计算逻辑
python3 -c "from timeline_manager import TimelineManager; tm = TimelineManager('2026-03-20'); print(tm.get_date_mapping('001'))"
```

### 问题3: Profile 未找到或 Gateway 未启动

**错误信息**:
```
Error: Profile 'rescue' not found or gateway not running
```

**解决**:
```bash
# 检查 profile 是否存在
openclaw --profile rescue status

# 如果不存在，先设置
openclaw --profile rescue setup
openclaw --profile rescue gateway install
openclaw --profile rescue gateway start
```

### 问题4: 端口冲突

**错误信息**:
```
Error: port already in use
```

**解决**:
```bash
# 检查端口占用
lsof -i :18789
lsof -i :19001

# 确保不同 profile 的端口间隔至少20
openclaw --profile main config set gateway.port 18789
openclaw --profile rescue config set gateway.port 19001
```

### 问题5: Workspace 权限错误

**错误信息**:
```
Permission denied: ./test_workspaces/CASE_001_xxx/content-agent/
```

**解决**:
```bash
# 检查目录权限
ls -ld ./test_workspaces

# 修复权限
chmod 755 ./test_workspaces
chown -R $(whoami) ./test_workspaces
```

### 问题6: 离线断言工具找不到断言定义

**原因**: 原始JSON中缺少断言内容定义

**解决**:
- 确保 test_runner 生成的 JSON 包含 `assertions` 或 `assertion_results` 字段
- 如果测试手册中的断言格式不标准，可能需要手动补充

### 问题7: LLM判断置信度普遍偏低

**可能原因**:
- 模型选择不当（如轻量级模型理解能力不足）
- 断言描述不够明确
- 时间线混乱导致上下文不匹配（v6.0 前的问题）

**解决**:
```bash
# 使用更强的模型
python3 offline_assertion_runner.py --input results/xxx.json --model gpt-4o

# 检查时间线是否正确（v6.0）
python3 test_runner.py --case 001 --timeline-preview --base-date 2026-03-20

# 或调整置信度阈值（仅作显示调整）
python3 offline_assertion_runner.py --input results/xxx.json --confidence-threshold 0.6
```

### 问题8: Workspace软链接失效

**错误信息**:
```
ls: cannot access 'test_workspaces/latest/CASE_001': No such file or directory
```

**解决**:
```bash
# 重新创建软链接
cd test_workspaces/latest
rm -f CASE_001
ln -s ../CASE_001_20260317_152145_a1b2 CASE_001

# 或重新运行测试，会自动更新软链接
python3 test_runner.py --case 001 --mode openviking --auto --workspace-mode dynamic
```

---

## 🚀 下一步

1. **执行带时间线的多Gateway测试**:
   ```bash
   # 测试 main 和 rescue 两个实例，使用动态时间线和Workspace
   python3 test_runner.py --case 001 --mode openviking --auto --judge --profile main \
       --base-date 2026-03-01 \
       --workspace-mode dynamic --workspace-cleanup
   
   python3 test_runner.py --case 001 --mode openviking --auto --judge --profile rescue \
       --base-date 2026-03-01 \
       --workspace-mode dynamic --workspace-cleanup
   ```

2. **时间线一致性验证**:
   ```bash
   # 验证不同基准日期的测试一致性
   python3 test_runner.py --case 001 --mode openviking --auto --base-date 2026-03-01
   python3 test_runner.py --case 001 --mode openviking --auto --base-date 2026-03-15
   # 对比两个结果，除日期外其他内容应完全一致
   ```

3. **离线审计历史测试**:
   ```bash
   # 对过去一周的测试结果进行批量断言审计
   python3 offline_assertion_runner.py --input "results/*.json" --output ./weekly_audit --format all
   ```

4. **对比分析报告**:
   - 对比不同 Profile 的测试结果一致性
   - 对比 Baseline 和 OpenViking 模式的断言通过率
   - 对比不同 Workspace 模式（static vs dynamic）的测试稳定性
   - **对比不同基准日期的时间线稳定性**（v6.0 新增）