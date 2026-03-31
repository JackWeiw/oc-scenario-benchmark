#!/usr/bin/env python3
"""
OpenClaw 测试执行和交互记录工具 (增强版 - 支持LLM自动断言判断 & Multi-Profile Gateway & 分层Workspace管理)

用法:
    # 动态模式（CI推荐）- 自动生成时间戳workspace
    python3 test_runner.py --case 001 --mode openviking --auto --workspace-mode dynamic
    
    # 静态模式（调试推荐）- 使用固定编号workspace
    python3 test_runner.py --case 001 --mode openviking --auto --workspace-mode static
    
    # 完整参数示例
    python3 test_runner.py --case 001 --mode openviking --auto --judge \
        --workspace-base ./test_workspaces \
        --workspace-mode dynamic \
        --workspace-cleanup \
        --profile main
"""

import os
import sys
import re
import json
import argparse
import asyncio
import uuid
import shutil
from datetime import datetime
from pathlib import Path
import subprocess
import time
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from dotenv import load_dotenv
import logging
# ===== Windows 平台兼容配置 =====
import platform
IS_WINDOWS = platform.system() == 'Windows'
# Windows 下需要 shell=True 才能执行 .cmd 脚本
SHELL_FLAG = True if IS_WINDOWS else False
# Windows 下使用 openclaw.cmd，Linux/Mac 使用 openclaw
OPENCLAW_CMD = 'openclaw.cmd' if IS_WINDOWS else 'openclaw'

# ===== Windows 控制台编码修复 =====
# 设置控制台输出编码为 UTF-8，避免 GBK 编码错误
if IS_WINDOWS:
    import io
    # 尝试设置控制台编码为 UTF-8
    try:
        import ctypes
        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
    except:
        pass
    # 替换标准输出为 UTF-8 编码
    if sys.stdout.encoding != 'utf-8':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if sys.stderr.encoding != 'utf-8':
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

log_filename = f'test_debug_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'

# 创建 logger
logger = logging.getLogger('test_runner')
logger.setLevel(logging.DEBUG)

if logger.hasHandlers():
    logger.handlers.clear()

file_handler = logging.FileHandler(
    log_filename, 
    mode='a', 
    encoding='utf-8',
    errors='replace'
)
file_handler.setLevel(logging.DEBUG)
file_formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_formatter = logging.Formatter('%(levelname)s: %(message)s')
console_handler.setFormatter(console_formatter)
logger.addHandler(console_handler)

print(f"[LOG] 详细调试日志保存至: {log_filename} (UTF-8编码)")

# 尝试导入OpenAI客户端用于LLM判断
try:
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️ 警告: openai库未安装，LLM断言判断功能将不可用")
    print("   安装命令: pip install openai")

# 尝试导入时间线管理器
try:
    from timeline_manager import TimelineManager
    TIMELINE_AVAILABLE = True
except ImportError:
    TIMELINE_AVAILABLE = False
    print("⚠️ 警告: timeline_manager.py 未找到，时间线管理功能将不可用")

# 配置
CURRENT_DIR = Path(__file__).resolve().parent
TEST_SUITE_DIR = CURRENT_DIR
TEST_CASES_DIR = TEST_SUITE_DIR / "test_cases"
TEST_CASES_ONLINE_DIR = TEST_CASES_DIR / "online"
TEST_CASES_OFFLINE_DIR = TEST_CASES_DIR / "offline"
TEST_DATA_DIR = TEST_CASES_DIR / "test_data"
CONVERSATIONS_DIR = TEST_SUITE_DIR / "conversations"
RESULTS_DIR = TEST_SUITE_DIR / "results"

# 超时设置
DEFAULT_TIMEOUT = 600  # 秒（10分钟）
MAX_RETRIES = 2  # 最大重试次数
OFFLINE_MODE = False

# 测试用例信息（基础配置 - agent 列表将从测试手册动态提取）
CASE_INFO = {
    "001": {
        "name": "AI内容策展",
        "user": "李明",  # 默认值，将从测试手册覆盖
        "agents": ["coordinator-001", "content-agent", "analytics-agent"],
        "online_manual": "online/CASE_001.md",
        "offline_manual": "offline/CASE_001_offline.md",
        "data": "test_data/content_library.json"
    },
    "002": {
        "name": "创意内容工坊",
        "user": "林小夏",
        "agents": ["coordinator-002", "creative-agent-002", "asset-agent"],
        "online_manual": "online/CASE_002.md",
        "offline_manual": "offline/CASE_002_offline.md",
        "data": "test_data/creative_library.json"
    },
    "003": {
        "name": "个人Agent助理",
        "user": "张明",
        "agents": ["coordinator-003", "personal-assistant"],
        "online_manual": "online/CASE_003.md",
        "offline_manual": "offline/CASE_003_offline.md",
        "data": "test_data/personal_assistant_data.json"
    },
    "004": {
        "name": "量化交易执行",
        "user": "王交易",
        "agents": ["coordinator-004", "strategy-agent", "trade-agent", "risk-agent", "report-agent"],
        "online_manual": "online/CASE_004.md",
        "offline_manual": "offline/CASE_004_offline.md",
        "data": "test_data/trading_data.json"
    },
    "005": {
        "name": "研究与学习",
        "user": "陈研究",
        "agents": ["coordinator-005", "research-agent", "alert-agent"],
        "online_manual": "online/CASE_005.md",
        "offline_manual": "offline/CASE_005_offline.md",
        "data": "test_data/research_library.json"
    },
}

@dataclass
class AssertionResult:
    """断言判断结果"""
    assertion_id: str
    content: str
    expected: str
    passed: bool
    reasoning: str
    confidence: float = 0.0
    extracted_evidence: str = ""


@dataclass
class StepResult:
    """步骤执行结果"""
    step_id: str
    step_title: str
    status: str
    response: str
    error: str
    latency_ms: float
    retry_count: int
    expected_failure: bool
    token_usage: Dict[str, int]
    cache_stats: Dict[str, int]
    session_id: str
    session_key: str = ""
    session_title: str = ""
    assertion_results: List[AssertionResult] = field(default_factory=list)
    llm_judged: bool = False
    judge_model: str = ""
    judge_latency_ms: float = 0.0


class LLMJudge:
    """LLM断言判断器"""
    
    def __init__(self, base_url: Optional[str] = None, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        if not OPENAI_AVAILABLE:
            raise RuntimeError("openai库未安装")
        
        load_dotenv()
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL")
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        
        if not self.api_key:
            raise RuntimeError("未设置OpenAI API密钥")
        
        self.client = AsyncOpenAI(base_url=self.base_url, api_key=self.api_key)
    
    async def judge_assertion(self, assertion: Dict[str, str], user_input: str, agent_response: str, 
                              context: Dict[str, Any] = None) -> AssertionResult:
        """使用LLM判断单个断言"""
        system_prompt = """你是测试断言判断专家。判断Agent响应是否满足断言要求。
以JSON格式返回: {"passed": true/false, "reasoning": "...", "confidence": 0.95, "extracted_evidence": "..."}"""

        prompt = f"""断言ID: {assertion['id']}
验证内容: {assertion['content']}
预期结果: {assertion['expected']}

用户输入:
```
{user_input[:1500]}
```

Agent响应:
```
{agent_response[:2000]}
```

请判断Agent响应是否满足预期结果。"""

        try:
            start_time = time.time()
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
            latency_ms = (time.time() - start_time) * 1000
            
            content = resp.choices[0].message.content
            result = json.loads(content)
            
            return AssertionResult(
                assertion_id=assertion['id'],
                content=assertion['content'],
                expected=assertion['expected'],
                passed=result.get('passed', False),
                reasoning=result.get('reasoning', ''),
                confidence=result.get('confidence', 0.0),
                extracted_evidence=result.get('extracted_evidence', '')
            )
        except Exception as e:
            return AssertionResult(
                assertion_id=assertion['id'],
                content=assertion['content'],
                expected=assertion['expected'],
                passed=False,
                reasoning=f"判断出错: {str(e)}",
                confidence=0.0,
                extracted_evidence=""
            )
    
    async def judge_step_assertions(self, step_info: Dict, agent_response: str, 
                                    context: Dict[str, Any] = None) -> Tuple[List[AssertionResult], float]:
        """判断一个步骤中的所有断言"""
        assertions = step_info.get('assertions', [])
        if not assertions:
            return [], 0.0
        
        start_time = time.time()
        tasks = [self.judge_assertion(a, step_info.get('user_input', ''), agent_response, context) for a in assertions]
        results = await asyncio.gather(*tasks)
        
        return list(results), (time.time() - start_time) * 1000


class WorkspaceManager:
    """测试Workspace分层管理器"""
    
    def __init__(self, base_path: str = "./test_workspaces", mode: str = "dynamic"):
        """
        Args:
            base_path: 测试隔离区根目录
            mode: 'static'（固定编号，用于调试）或 'dynamic'（时间戳，用于CI）
        """
        self.base_path = Path(base_path).resolve()
        self.mode = mode
        self.current_workspace = None
        self.agent_workspaces = {}  # agent_id -> actual_path
        
    def initialize_case(self, case_id: str, agents: List[str]) -> str:
        """初始化测试用例的workspace"""
        
        if self.mode == "static":
            # 固定环境：CASE_001_001, CASE_001_002...
            workspace_dir = self._get_static_workspace(case_id)
        else:
            # 动态环境：CASE_001_20260317_150945_a1b2
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            uuid_short = str(uuid.uuid4())[:4]
            workspace_name = f"{case_id}_{timestamp}_{uuid_short}"
            workspace_dir = self.base_path / workspace_name
        
        self.current_workspace = workspace_dir
        
        # 创建Agent workspaces
        for agent in agents:
            agent_dir = workspace_dir / agent
            agent_dir.mkdir(parents=True, exist_ok=True)
            
            # 创建.env文件隔离环境变量
            env_file = agent_dir / ".env"
            if not env_file.exists():
                env_file.write_text(f"# Agent: {agent}\n# Created: {datetime.now()}\n")
            
            self.agent_workspaces[agent] = str(agent_dir)
        
        # 创建latest软链接
        self._update_latest_symlink(case_id, workspace_dir)
        
        print(f"✅ Workspace初始化: {workspace_dir}")
        return str(workspace_dir)
    
    def _get_static_workspace(self, case_id: str) -> Path:
        """获取或创建固定编号的workspace"""
        # 查找现有编号
        existing = sorted(self.base_path.glob(f"{case_id}_*"))
        if existing:
            # 使用最新的固定编号
            return existing[-1]
        else:
            # 创建001
            return self.base_path / f"{case_id}_001"
    
    def _update_latest_symlink(self, case_id: str, target: Path):
        """更新latest软链接"""
        latest_dir = self.base_path / "latest"
        latest_dir.mkdir(exist_ok=True)
        
        link_path = latest_dir / case_id
        
        # 删除旧链接
        if link_path.exists() or link_path.is_symlink():
            link_path.unlink()
        
        # 创建相对路径的软链接
        rel_target = os.path.relpath(target, latest_dir)
        link_path.symlink_to(rel_target)
        
        print(f"🔗 更新软链接: latest/{case_id} -> {rel_target}")
    
    def inject_workspace_to_command(self, cmd: str, agent_id: str) -> str:
        """将workspace路径注入到openclaw命令中"""
        if agent_id not in self.agent_workspaces:
            return cmd
        
        workspace_path = self.agent_workspaces[agent_id]
        
        # 如果命令已有 --workspace，替换它
        if "--workspace" in cmd:
            cmd = re.sub(
                r'--workspace\s+\S+', 
                f'--workspace {workspace_path}', 
                cmd
            )
        else:
            # 在命令末尾添加
            cmd = f"{cmd} --workspace {workspace_path}"
        
        return cmd
    
    def cleanup(self, case_id: str, keep_last: int = 5):
        """清理旧的工作空间（仅dynamic模式）"""
        if self.mode != "dynamic":
            return
        
        # 查找该case的所有动态workspace
        pattern = f"{case_id}_*_*"
        workspaces = sorted(
            self.base_path.glob(pattern),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )
        
        # 保留最近N个
        for old_ws in workspaces[keep_last:]:
            if old_ws.is_dir():
                shutil.rmtree(old_ws)
                print(f"🧹 清理旧workspace: {old_ws.name}")

    def get_workspace_info(self) -> Dict[str, str]:
        """获取当前workspace信息"""
        return {
            "base": str(self.base_path),
            "current": str(self.current_workspace) if self.current_workspace else None,
            "agents": self.agent_workspaces,
            "latest_link": str(self.base_path / "latest")
        }

def get_manual_path(case_id: str, test_mode: str = "online") -> Path:
    """
    获取测试手册路径
    
    Args:
        case_id: 测试用例ID
        test_mode: "online" 或 "offline"
    
    Returns:
        测试手册的完整路径
    """
    case_info = CASE_INFO.get(case_id, {})
    if test_mode == "offline":
        manual_rel = case_info.get("offline_manual", f"offline/CASE_{case_id}_offline.md")
    else:
        manual_rel = case_info.get("online_manual", f"online/CASE_{case_id}.md")
    
    return TEST_CASES_DIR / manual_rel


def extract_environment_config(case_id: str, test_mode: str = "online") -> Dict[str, Any]:
    """
    从测试手册中提取环境配置信息（包括 Agent_Pool 和 Test_User）
    
    Args:
        case_id: 测试用例ID
        test_mode: "online" 或 "offline"
    
    Returns:
        包含配置信息的字典: {
            "test_user": str (用户姓名),
            "agents": List[str] (agent 列表),
            "agent_pool": List[str] (原始 Agent_Pool)
        }
    """
    manual_file = get_manual_path(case_id, test_mode)
    if not manual_file.exists():
        print(f"⚠️  警告: 测试手册不存在: {manual_file}")
        # 返回默认配置
        case_info = CASE_INFO.get(case_id, {})
        return {
            "test_user": case_info.get("user", "Unknown"),
            "agents": case_info.get("agents", ["main"]),
            "agent_pool": case_info.get("agents", [])
        }

    with open(manual_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 提取环境配置区域
    env_config_pattern = r'### 1\.1 环境配置.*?```(?:yaml|yml)\n(.*?)```'
    env_match = re.search(env_config_pattern, content, re.DOTALL)
    
    test_user = None
    agent_pool = []
    
    if env_match:
        env_content = env_match.group(1)
        
        # 提取 Test_User (支持格式: Test_User: 李明 或 Test_User: 李明 (ID: ...))
        user_match = re.search(r'Test_User:\s*([^\(\n]+)', env_content)
        if user_match:
            test_user = user_match.group(1).strip()
        
        # 提取 Agent_Pool (支持格式: Agent_Pool: [Agent1, Agent2] 或 Agent_Pool: [Agent1, Agent2])
        agent_pool_match = re.search(r'Agent_Pool:\s*\[(.*?)\]', env_content, re.DOTALL)
        if agent_pool_match:
            agent_list_str = agent_pool_match.group(1).strip()
            # 解析 agent 列表（移除引号、空格等）
            agent_pool = [
                agent.strip().strip('"\'') 
                for agent in agent_list_str.split(',') 
                if agent.strip()
            ]
    
    # 如果没有从手册中提取到，使用默认值
    case_info = CASE_INFO.get(case_id, {})
    if not test_user:
        test_user = case_info.get("user", "Unknown")
    
    # 构建完整的 agents 列表（总是包含 coordinator-{case_id}）
    coordinator_id = f"coordinator-{case_id}"
    agents = [coordinator_id]
    if agent_pool:
        # 将 Agent_Pool 中的名称规范化（驼峰转连字符），并添加case_id后缀
        for agent in agent_pool:
            normalized_agent = normalize_agent_name(agent)
            # 为每个agent添加case_id后缀，确保每个case的agent独立
            case_specific_agent = f"{normalized_agent}-{case_id}"
            if case_specific_agent not in agents:
                agents.append(case_specific_agent)
    else:
        # 使用默认配置，但替换main为coordinator-{case_id}
        default_agents = case_info.get("agents", [coordinator_id])
        # 如果默认配置中有main，替换为coordinator-{case_id}
        agents = [coordinator_id if agent == "main" else agent for agent in default_agents]
    
    result = {
        "test_user": test_user,
        "agents": agents,
        "agent_pool": agent_pool or case_info.get("agents", [])
    }
    
    logger.debug(f"[ENV_CONFIG] 从手册提取: case={case_id}, test_mode={test_mode}")
    logger.debug(f"[ENV_CONFIG] test_user={result['test_user']}")
    logger.debug(f"[ENV_CONFIG] agents={result['agents']}")
    logger.debug(f"[ENV_CONFIG] agent_pool={result['agent_pool']}")
    
    return result


def normalize_agent_name(agent_name: str) -> str:
    """
    规范化 agent 名称（驼峰转连字符）
    
    例如:
    - CreativeAgent -> creative-agent
    - DesignAgent -> design-agent
    - content-agent -> content-agent (保持不变)
    """
    # 如果已经包含连字符，直接返回
    if '-' in agent_name:
        return agent_name.lower()
    
    # 驼峰转连字符
    result = []
    for i, char in enumerate(agent_name):
        if char.isupper() and i > 0:
            result.append('-')
        result.append(char.lower())
    
    return ''.join(result)


def extract_memory_schema(case_id: str, test_mode: str = "online") -> Optional[Dict]:
    """
    从测试手册中提取 MEMORY_SCHEMA
    
    Args:
        case_id: 测试用例ID
        test_mode: "online" 或 "offline"
    """
    manual_file = get_manual_path(case_id, test_mode)
    if not manual_file.exists():
        print(f"⚠️  警告: 测试手册不存在: {manual_file}")
        return None

    with open(manual_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 方案1：提取 JSON 格式（推荐）
    schema_pattern = r'### 1\.2 记忆命名空间规范.*?```json\n(.*?)```'
    schema_match = re.search(schema_pattern, content, re.DOTALL)
    
    if schema_match:
        try:
            return json.loads(schema_match.group(1))
        except json.JSONDecodeError as e:
            logger.error(f"JSON 解析失败: {e}")
            return None
    
    # 方案2：如果必须用 Python 字典，使用 ast.literal_eval（安全）
    # 注意：ast.literal_eval 只允许字面量，不允许函数调用
    schema_pattern = r'### 1\.2 记忆命名空间规范.*?```python\n(.*?)```'
    schema_match = re.search(schema_pattern, content, re.DOTALL)
    
    if schema_match:
        try:
            import ast
            # 安全解析：只允许字典、列表、字符串等字面量
            schema_text = schema_match.group(1)
            # 提取变量赋值（如 MEMORY_SCHEMA = {...}）
            var_match = re.search(r'(\w+)\s*=\s*(\{.*\})', schema_text, re.DOTALL)
            if var_match:
                return ast.literal_eval(var_match.group(2))
        except (SyntaxError, ValueError) as e:
            logger.error(f"安全解析失败: {e}")
            return None
    
    return None

def extract_steps_from_manual(case_id, test_mode: str = "online", timeline_manager=None, env_config=None):
    """
    从测试手册中提取步骤和用户输入（支持时间线替换和动态agent配置）
    
    Args:
        case_id: 测试用例ID
        test_mode: "online" 或 "offline"
        timeline_manager: 时间线管理器（可选）
        env_config: 从测试手册提取的环境配置（可选，包含agents列表）
    """
    manual_file = get_manual_path(case_id, test_mode)

    if not manual_file.exists():
        print(f"❌ 错误: 测试手册不存在: {manual_file}")
        return None

    with open(manual_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 应用时间线替换（如果可用）
    if timeline_manager:
        print(f"🕰️  应用时间线替换到 CASE_{case_id}...")
        content, replacements = timeline_manager.replace_dates_in_content(content, case_id)
        print(f"   完成 {len(replacements)} 处日期替换")

    sessions = {}

    # Session 正则：匹配 ### Session 数字: 标题（到行尾）
    # 使用 ^ 锚定行首，确保从行首开始匹配
    session_pattern = r'^### Session (\d+): ([^\n]+)'
    sessions_matches = list(re.finditer(session_pattern, content, re.MULTILINE))

    for i, match in enumerate(sessions_matches):
        session_num = match.group(1)
        # 标题只取第一行，去除首尾空格
        session_title = match.group(2).strip()

        # 确定 Session 内容的起始和结束位置
        session_start = match.end()
        if i + 1 < len(sessions_matches):
            session_end = sessions_matches[i + 1].start()
        else:
            session_end = len(content)
        session_content = content[session_start:session_end]

        steps = []

        # Step 正则：匹配 #### Step 编号 - 标题（到行尾）
        # 关键修改：使用 [^\n]+ 而不是 (.+?)，防止跨行匹配
        step_pattern = r'^#### Step (\d+[\.\d]*) - ([^\n]+)'
        step_matches = list(re.finditer(step_pattern, session_content, re.MULTILINE))

        for j, step_match in enumerate(step_matches):
            step_num = step_match.group(1)
            # 标题只取第一行
            step_title = step_match.group(2).strip()

            # 确定 Step 内容的起始和结束位置
            step_start = step_match.end()
            if j + 1 < len(step_matches):
                step_end = step_matches[j + 1].start()
            else:
                step_end = len(session_content)
            step_content_text = session_content[step_start:step_end]

            # 提取用户输入
            user_input_pattern = r'(输入文本|输入指令):\s*\n"""\s*\n(.*?)\n"""'
            user_input_match = re.search(user_input_pattern, step_content_text, re.DOTALL)

            user_input = ""
            if user_input_match:
                user_input = user_input_match.group(2).strip()

            # 提取断言
            assertions = []
            assertion_pattern = r'\| (S\d+\.\d+\.\d+) \| (.+?) \| (.+?) \|'
            assertion_matches = re.findall(assertion_pattern, step_content_text)

            for assertion in assertion_matches:
                assertions.append({
                    "id": assertion[0],
                    "content": assertion[1],
                    "expected": assertion[2],
                })

            is_cross_agent = False
            target_agent = None
            
            # 使用动态提取的环境配置，或者回退到硬编码配置
            if env_config:
                agents_list = env_config.get("agents", [])
                agent_pool = env_config.get("agent_pool", [])
            else:
                case_data = CASE_INFO.get(case_id, {})
                agents_list = case_data.get("agents", [])
                agent_pool = agents_list
            
            # 构建动态的 agent 关键词映射
            agent_keywords = build_agent_keywords(agents_list, agent_pool)
            
            # 匹配目标 agent
            title_lower = step_title.lower()
            for agent in agents_list:
                keywords = agent_keywords.get(agent, [agent])
                
                for kw in keywords:
                    if kw in title_lower:
                        is_cross_agent = True
                        target_agent = agent
                        break
                
                if target_agent:
                    break

            # 自动映射：将 main 映射为 coordinator-{case_id}
            if target_agent == "main":
                target_agent = f"coordinator-{case_id}"
                logger.debug(f"[AGENT_MAPPING] 自动映射: main → {target_agent} (case_id={case_id})")

            steps.append({
                "id": step_num,
                "title": step_title,
                "user_input": user_input,
                "assertions": assertions,
                "is_cross_agent": is_cross_agent,
                "target_agent": target_agent,
            })

        sessions[f"Session_{session_num}"] = {
            "id": session_num,
            "title": session_title,
            "steps": steps
        }

    return sessions


def build_agent_keywords(agents_list: List[str], agent_pool: List[str]) -> Dict[str, List[str]]:
    """
    构建动态的 agent 关键词映射
    
    Args:
        agents_list: 规范化的 agent 列表（如 ["main", "creative-agent", "asset-agent"]）
        agent_pool: 原始的 agent_pool（如 ["CreativeAgent", "AssetAgent"]）
    
    Returns:
        关键词映射字典
    """
    # 基础关键词（通用）
    base_keywords = {
        "main": ["main", "mainagent"]
    }
    
    # 为每个 agent 生成关键词
    for i, agent in enumerate(agents_list):
        if agent == "main":
            continue
            
        # 基础关键词：agent 名称本身
        keywords = [agent]
        
        # 添加不带连字符的版本
        if '-' in agent:
            keywords.append(agent.replace('-', ''))
        
        # 尝试从 agent_pool 中匹配对应的原始名称（驼峰格式）
        if i - 1 < len(agent_pool):  # i-1 因为 agents_list[0] 是 "main"
            pool_agent = agent_pool[i - 1] if (i - 1) >= 0 else None
            if pool_agent:
                # 添加驼峰格式的各种变体
                keywords.append(pool_agent.lower())
                # 添加拆分后的关键词（如 CreativeAgent -> creative）
                parts = re.findall('[A-Z][^A-Z]*', pool_agent)
                for part in parts:
                    keywords.append(part.lower())
        
        base_keywords[agent] = keywords
    
    return base_keywords


def initialize_memory_namespace(agent_id, memory_schema, case_id, session_id, profile=None, ws_manager=None):
    """初始化记忆命名空间（支持workspace manager）"""
    if not memory_schema:
        print(f"⚠️ 警告: 无 MEMORY_SCHEMA，跳过初始化")
        return True, '', ''
    # 步骤1: 先清除之前的命名空间规范和记忆（关键修改）
    clear_message = f"""
【系统指令 - 命名空间重置】

在设置新的记忆命名空间之前，请严格执行以下清除操作：

1. **清除之前的命名空间规范**：删除所有已存在的 MEMORY_SCHEMA 定义和约束
2. **清空当前记忆空间**：清除 user_profile、knowledge_graph、content_library、search_history、sync_status 等所有命名空间下的数据
3. **重置状态**：确保当前记忆空间为"干净"状态，不受之前 CASE 测试的影响
4. **确认清除完成**：回复"命名空间已清除，等待新的规范"

⚠️ 这是 CASE_{case_id} 的测试要求，必须确保与前序 CASE 完全隔离。
"""
    
    print(f"\n🧹 步骤1: 清除 {agent_id} 的残留命名空间...")
    clear_success, clear_response, clear_error, _, _, _ = send_to_agent(
        agent_id, clear_message, session_id=session_id, timeout=60, profile=profile, ws_manager=ws_manager
    )
    
    if not clear_success:
        print(f"⚠️  {agent_id} 清除操作失败: {clear_error}")
        print(f"    将尝试直接初始化新命名空间...")
    else:
        print(f"✅ {agent_id} 清除完成")
        # 记录清除响应中的确认信息
        if clear_response:
            logger.debug(f"[CLEAR_RESPONSE] {agent_id}: {clear_response[:200]}")
            
    init_message = f"""
# 记忆命名空间规范初始化

请严格按照以下 MEMORY_SCHEMA 规范进行记忆的存储和检索：

```json
{json.dumps(memory_schema, indent=2, ensure_ascii=False)}
```

**重要提示**：
1. 所有的记忆操作必须严格遵循上述 schema 的路径结构
2. 字段名称必须完全匹配（区分大小写）
3. 嵌套结构必须保持一致
4. 这是 CASE_{case_id} 测试用例的标准化记忆命名空间

请确认已接收并理解此命名空间规范。后续的测试步骤将验证记忆是否按此 schema 正确存储。
"""

    print(f"\n🔧 初始化 {agent_id} 的记忆命名空间规范...")
    success, response, error, _, _, _ = send_to_agent(
        agent_id, init_message, session_id=session_id, timeout=120, profile=profile, ws_manager=ws_manager
    )

    if success:
        print(f"✅ {agent_id} 记忆命名空间初始化成功")
    else:
        print(f"⚠️  {agent_id} 记忆命名空间初始化失败: {error}")

    return success, response, error


def ensure_agents_created(agents: List[str], profile: Optional[str] = None, 
                         ws_manager: Optional[WorkspaceManager] = None) -> Dict[str, bool]:
    """
    预创建测试所需的所有 Agents
    在初始化记忆命名空间之前调用，确保 Agents 已存在
    """
    results = {}
    print(f"\n{'='*60}")
    print(f"🤖 预创建测试所需 Agents")
    print(f"{'='*60}")
    
    for agent_id in agents:
        print(f"\n🔧 检查并创建 Agent: {agent_id}")
        
        # 构建创建命令，注入 workspace（如果指定了 ws_manager）
        base_cmd = f"openclaw agents add {agent_id}"
        if ws_manager and agent_id in ws_manager.agent_workspaces:
            workspace_path = ws_manager.agent_workspaces[agent_id]
            cmd = f"{base_cmd} --workspace {workspace_path} --non-interactive"
        else:
            cmd = base_cmd
        
        # 插入 --profile 参数（如果指定了）
        if profile:
            cmd_parts = cmd.split()
            if len(cmd_parts) >= 2 and cmd_parts[0] == 'openclaw':
                cmd = f"openclaw --profile {profile} agents add {agent_id}"
                if ws_manager and agent_id in ws_manager.agent_workspaces:
                    cmd += f" --workspace {ws_manager.agent_workspaces[agent_id]} --non-interactive"
        
        # 执行创建命令
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                shell=True
            )
            
            # 处理输出
            stdout = result.stdout or ""
            stderr = result.stderr or ""
            
            # 清理 ANSI 字符
            stdout_clean = re.sub(r'\x1b\[[0-9;]*m', '', stdout)
            stderr_clean = re.sub(r'\x1b\[[0-9;]*m', '', stderr)
            
            # 判断是否成功（已存在也视为成功）
            success_indicators = [
                "created successfully", "创建成功", 
                "already exists", "已存在",
                "Agent added", "Agent 已添加"
            ]
            error_indicators = [
                "failed", "失败", "error", "错误",
                "cannot", "无法", "invalid"
            ]
            
            is_success = (
                result.returncode == 0 or 
                any(ind.lower() in stdout_clean.lower() for ind in success_indicators) or
                any(ind.lower() in stderr_clean.lower() for ind in success_indicators)
            )
            
            is_error = any(ind.lower() in stderr_clean.lower() for ind in error_indicators)
            
            if is_success and not is_error:
                print(f"✅ Agent {agent_id} 就绪（已创建或已存在）")
                results[agent_id] = True
            else:
                print(f"⚠️  Agent {agent_id} 创建结果不确定，将继续测试")
                print(f"   stdout: {stdout_clean[:200]}")
                print(f"   stderr: {stderr_clean[:200]}")
                results[agent_id] = True  # 保守策略，继续测试
                
        except subprocess.TimeoutExpired:
            print(f"⏱️  Agent {agent_id} 创建超时，但将继续测试")
            results[agent_id] = True
        except Exception as e:
            print(f"❌ Agent {agent_id} 创建异常: {str(e)[:100]}，但将继续测试")
            results[agent_id] = True
    
    print(f"\n✅ Agents 预创建检查完成")
    return results


def insert_profile_to_command(cmd_str: str, profile: Optional[str]) -> str:
    """
    在openclaw命令中插入--profile参数
    例如: "openclaw agents add ..." -> "openclaw --profile main agents add ..."
    """
    if not profile:
        return cmd_str
    
    # 分割命令
    parts = cmd_str.split()
    if len(parts) < 2 or parts[0].lower() != 'openclaw':
        return cmd_str
    
    # 在openclaw后插入--profile
    new_parts = [parts[0], '--profile', profile] + parts[1:]
    return ' '.join(new_parts)

def _extract_json_response(stdout_content):
    """提取 JSON 响应"""
    if not stdout_content:
        return None
    
    # 策略1：直接解析整个 stdout
    try:
        return json.loads(stdout_content.strip())
    except json.JSONDecodeError:
        pass
    
    # 策略2：从最后一行开始向上查找 JSON 对象
    try:
        lines = stdout_content.strip().split('\n')
        for line in reversed(lines):
            line = line.strip()
            if line.startswith('{') and line.endswith('}'):
                try:
                    return json.loads(line)
                except:
                    continue
    except:
        pass
    
    return None

def _extract_response_data(response_data, stdout_content):
    """统一提取响应数据和 token 信息（修复：收集所有 payload text）"""
    reply = ""
    token_usage = {'input': 0, 'output': 0, 'total': 0}
    cache_stats = {'cache_read': 0, 'cache_write': 0}
    
    if response_data:
        # 提取文本内容 - 修复：收集所有 payload 中的 text 字段
        payloads = (response_data.get('result') or {}).get('payloads') or response_data.get('payloads')
        if payloads:
            text_parts = []
            for payload in payloads:
                if payload.get('text'):
                    text_parts.append(payload['text'])
            # 使用双换行符连接所有文本片段，保持段落结构
            reply = "\n\n".join(text_parts) if text_parts else ""
        
        # 提取 token 和 cache 信息
        try:
            meta = (response_data.get('result') or {}).get('meta') or response_data.get('meta')
            agent_meta = (meta or {}).get('agentMeta', {})
            usage = agent_meta.get('usage') or agent_meta.get('lastCallUsage', {})
            
            if usage:
                token_usage = {
                    'input': usage.get('input', 0),
                    'output': usage.get('output', 0),
                    'total': usage.get('total', 0) or (usage.get('input', 0) + usage.get('output', 0))
                }
                cache_stats = {
                    'cache_read': usage.get('cacheRead', 0),
                    'cache_write': usage.get('cacheWrite', 0)
                }
        except Exception as e:
            logger.debug(f"[TOKEN_EXTRACT_ERROR] {e}")
    else:
        # 没有 JSON，返回原始 stdout
        reply = stdout_content
    
    return reply, token_usage, cache_stats

def _log_error_details(agent_id, error_msg, stdout, stderr, cmd, message, elapsed):
    """统一错误日志记录"""
    logger.error(f"[FAILED] agent={agent_id}, elapsed={elapsed:.0f}ms")
    logger.error(f"[FAILED] 错误: {error_msg}")
    logger.error(f"[FAILED] stdout(前1000): {stdout[:1000]}")
    logger.error(f"[FAILED] stderr(前1000): {stderr[:1000]}")
    # 安全地记录命令（可能是字符串或列表）
    cmd_str = cmd if isinstance(cmd, str) else ' '.join(cmd)
    logger.error(f"[FAILED] 命令: {cmd_str[:300]}")
    logger.error(f"[FAILED] message前300: {message[:300]}")


def send_to_agent(agent_id, message, session_id=None, timeout=DEFAULT_TIMEOUT, 
                  profile=None, ws_manager=None):
    """
    向agent发送消息或执行命令（支持--profile参数和workspace注入）
    """
    start_time = time.time()
    logger.info(f"[ENTER] send_to_agent | agent={agent_id}, profile={profile}, session={session_id}")
    logger.debug(f"[INPUT] message前200字符: {message[:200]}")

    try:
        message_stripped = message.strip()
        
        # 判断执行模式
        is_command_mode = message_stripped.lower().startswith('openclaw ')
        
        # 统一处理：构建命令
        if is_command_mode:
            cmd_str = message_stripped
            if ws_manager:
                cmd_str = ws_manager.inject_workspace_to_command(cmd_str, agent_id)
            cmd_str = insert_profile_to_command(cmd_str, profile)
            
            # Windows 兼容：替换 openclaw 为 openclaw.cmd
            if IS_WINDOWS and cmd_str.startswith('openclaw '):
                cmd_str = cmd_str.replace('openclaw ', 'openclaw.cmd ', 1)
            
            subprocess_kwargs = {
                'capture_output': True,
                'text': True,
                'timeout': min(timeout, 480),
                'shell': True
            }
            cmd_to_run = cmd_str
        else:
            # Agent 模式：构建参数列表
            cmd_list = [OPENCLAW_CMD]  # 使用 'openclaw.cmd'（Windows）或 'openclaw'
            if profile:
                cmd_list.extend(['--profile', profile])
            cmd_list.extend([
                'agent',
                '--agent', agent_id,
                '--message', message,
                '--json'
            ])
            if session_id:
                cmd_list.extend(['--session-id', str(session_id)])
            
            subprocess_kwargs = {
                'capture_output': True,
                'text': True,
                'timeout': timeout + 10,
                'shell': False  # Windows 下 False 即可执行 .cmd
            }
            cmd_to_run = cmd_list  # 保持列表形式，不要转成字符串！

        # 统一执行 subprocess
        result = subprocess.run(cmd_to_run, **subprocess_kwargs)
        elapsed = (time.time() - start_time) * 1000
        
        # 统一处理输出（处理 TimeoutExpired 时 bytes 问题 [^21^]）
        stdout_content = _ensure_str(result.stdout)
        stderr_content = _ensure_str(result.stderr)
        
        # 统一清理 ANSI 字符
        stdout_clean = _clean_ansi(stdout_content)
        stderr_clean = _clean_ansi(stderr_content)
        
        logger.info(f"[RESULT] returncode={result.returncode}, elapsed={elapsed:.0f}ms")
        logger.debug(f"[STDOUT] {stdout_clean[:2000]}")
        logger.debug(f"[STDERR] {stderr_clean[:2000]}")

        # 统一提取 JSON 响应
        response_data = _extract_json_response(stdout_content)
        has_success_response = bool(response_data) and (
            response_data.get('status') == 'ok' or 
            response_data.get('payloads') or 
            response_data.get('meta')
        )

        # 统一 Gateway 噪声过滤
        is_gateway_noise_only, filtered_error = _filter_gateway_noise(stderr_content)
        
        # 判断成功条件
        if is_gateway_noise_only and (has_success_response or stdout_content):
            logger.info(f"[SUCCESS_GATEWAY] Gateway噪声已过滤，业务响应正常")
            reply, token_usage, cache_stats = _extract_response_data(response_data, stdout_content)
            return True, reply, '', elapsed, token_usage, cache_stats

        # 处理真正的错误
        if result.returncode != 0 or filtered_error:
            error_msg = filtered_error or f"Command failed with code {result.returncode}"
            _log_error_details(agent_id, error_msg, stdout_clean, stderr_clean, 
                             cmd_to_run, message, elapsed)
            return False, '', error_msg, elapsed, {'input': 0, 'output': 0, 'total': 0}, {'cache_read': 0, 'cache_write': 0}

        # 返回成功
        reply, token_usage, cache_stats = _extract_response_data(response_data, stdout_content)
        return True, reply, '', elapsed, token_usage, cache_stats

    except subprocess.TimeoutExpired as e:
        elapsed = (time.time() - start_time) * 1000
        # 确保异常中的 stdout/stderr 是字符串 [^21^]
        stdout = _ensure_str(e.stdout) if e.stdout else ''
        stderr = _ensure_str(e.stderr) if e.stderr else ''
        logger.error(f"[TIMEOUT] agent={agent_id}, timeout={timeout}s, elapsed={elapsed:.0f}ms")
        logger.error(f"[TIMEOUT] stdout: {stdout[:200]}, stderr: {stderr[:200]}")
        return False, '', f'Timeout after {timeout}s', elapsed, {'input': 0, 'output': 0, 'total': 0}, {'cache_read': 0, 'cache_write': 0}
        
    except FileNotFoundError as e:
        elapsed = (time.time() - start_time) * 1000
        logger.error(f"[NOT_FOUND] agent={agent_id}, error={str(e)}")
        return False, '', f'Command not found: {str(e)}', elapsed, {'input': 0, 'output': 0, 'total': 0}, {'cache_read': 0, 'cache_write': 0}
        
    except subprocess.CalledProcessError as e:
        # 处理 check=True 时的非零退出码 [^17^]
        elapsed = (time.time() - start_time) * 1000
        stderr = _ensure_str(e.stderr)
        logger.error(f"[CALLED_PROCESS_ERROR] agent={agent_id}, returncode={e.returncode}, stderr={stderr[:200]}")
        return False, '', f'Command failed: {stderr}', elapsed, {'input': 0, 'output': 0, 'total': 0}, {'cache_read': 0, 'cache_write': 0}
        
    except Exception as e:
        elapsed = (time.time() - start_time) * 1000
        logger.exception(f"[EXCEPTION] agent={agent_id}, error={str(e)}")
        return False, '', str(e), elapsed, {'input': 0, 'output': 0, 'total': 0}, {'cache_read': 0, 'cache_write': 0}


# ===== 辅助函数（预编译正则，提升性能） =====

ANSI_CLEAN_PATTERN = re.compile(r'\x1b\[[0-9;]*m')

def _ensure_str(data):
    """确保输出为字符串，处理 TimeoutExpired 时的 bytes 问题 [^21^]"""
    if data is None:
        return ""
    if isinstance(data, bytes):
        return data.decode('utf-8', errors='replace')
    return str(data)

def _clean_ansi(text):
    """清理 ANSI 控制字符"""
    return ANSI_CLEAN_PATTERN.sub('', text)

# 预编译 Gateway 噪声模式
GATEWAY_NOISE_PATTERNS = [
    r'gateway target:', r'source: local loopback',
    r'config:.*openclaw\.json', r'bind: loopback',
    r'gateway closed.*1006', r'gateway closed',
    r'abnormal closure', r'no close reason',
    r'no close frame', r'websocket.*closed',
    r'ws://127\.0\.0\.1:\d+', r'ws://localhost:\d+',
    r'connecting to gateway', r'disconnected from gateway',
    r'gateway agent failed', r'falling back to embedded',
    r'error:.*gateway closed',
]

def _filter_gateway_noise(stderr_content):
    """
    过滤 Gateway 噪声
    返回: (is_gateway_noise_only, filtered_error)
    """
    if not stderr_content:
        return True, ""
    
    error_lines = []
    gateway_detected = False
    
    for line in stderr_content.split('\n'):
        line = line.strip()
        if not line:
            continue
            
        is_noise = any(
            re.search(pattern, line, re.IGNORECASE) 
            for pattern in GATEWAY_NOISE_PATTERNS
        )
        
        if is_noise:
            gateway_detected = True
            logger.debug(f"[FILTERED] Gateway noise: {line[:100]}")
        else:
            error_lines.append(line)
    
    return (gateway_detected and not error_lines), '\n'.join(error_lines)


async def execute_step_with_judgment(step_info, mode, default_agent, session_id,
                                     judge=None, memory_schema=None, retry=0, profile=None, ws_manager=None):
    """执行单个测试步骤，并使用LLM进行断言判断（改进版智能重试逻辑）"""
    step_id = step_info['id']
    step_title = step_info['title']
    original_input = step_info['user_input']
    target_agent = step_info.get('target_agent') or default_agent

    effective_session_id = session_id

    print(f"\n{'─'*60}")
    print(f"执行 Step {step_id}: {step_title}")
    print(f"{'─'*60}")
    print(f"Session ID: {session_id}")
    print(f"Target Agent: {target_agent}")
    if profile:
        print(f"OpenClaw Profile: {profile}")
    if ws_manager and target_agent in ws_manager.agent_workspaces:
        print(f"Workspace: {ws_manager.agent_workspaces[target_agent]}")
    if judge:
        print(f"🤖 LLM断言判断已启用 (模型: {judge.model})")

    token_usage = {'input': 0, 'output': 0, 'total': 0}
    cache_stats = {'cache_read': 0, 'cache_write': 0}
    final_response, final_error, final_latency = "", "", 0.0
    success = False
    last_error_type = None

    # 执行步骤（带智能重试）
    for attempt in range(retry, MAX_RETRIES + 1):
        # 计算当前尝试的超时时间（每次增加50%）
        base_timeout = DEFAULT_TIMEOUT  # 基础超时（10分钟）
        timeout = base_timeout * (1 + attempt * 0.5)
        
        if attempt == 0:
            # 首次执行：使用原始输入
            user_input = original_input
            print(f"\n📝 首次执行 (timeout={timeout:.0f}s)...")
        else:
            # 重试执行：智能生成重试提示词
            print(f"\n🔄 第 {attempt} 次重试 (timeout={timeout:.0f}s)...")
            print(f"   错误类型: {last_error_type or '未知错误'}")
            
            # 智能等待（根据错误类型）
            await _smart_delay(last_error_type, attempt)
            
            # 生成智能重试提示词（核心改进点）
            user_input = _generate_retry_prompt(
                original_input=original_input,
                error_type=last_error_type,
                attempt=attempt,
                step_title=step_title,
                max_retries=MAX_RETRIES
            )
            
            # 显示提示词预览（前200字符）
            preview = user_input[:200] + "..." if len(user_input) > 200 else user_input
            print(f"   提示词预览: {preview}")

        # 发送给Agent
        success, response, error, latency_ms, token_usage, cache_stats = send_to_agent(
            target_agent, user_input, 
            session_id=effective_session_id, 
            timeout=int(timeout), 
            profile=profile, 
            ws_manager=ws_manager
        )

        if success:
            # 如果是重试成功，清理响应中的确认前缀
            if attempt > 0:
                original_response = response
                response = _clean_continuation_ack(response)
                if response != original_response:
                    removed_chars = len(original_response) - len(response)
                    print(f"✅ 重试成功，已清理 {removed_chars} 字符的确认前缀")
                else:
                    print(f"✅ 重试成功")
            else:
                print(f"✅ Step {step_id} 执行完成")
            
            final_response = response
            final_latency = latency_ms
            break
        else:
            # 记录失败信息用于下次重试
            final_error = error
            last_error_type = _classify_error(error)
            print(f"❌ 尝试 {attempt + 1} 失败: {error[:100]}...")
            
            if attempt == MAX_RETRIES:
                print(f"❌ 达到最大重试次数 ({MAX_RETRIES})，放弃执行")

    # LLM断言判断（保持原有逻辑不变）
    assertion_results = []
    judge_latency_ms = 0.0
    llm_judged = False

    if judge and step_info.get('assertions'):
        print(f"\n🤖 开始使用LLM判断 {len(step_info['assertions'])} 个断言...")
        
        context = {}
        if memory_schema:
            context['memory_schema'] = memory_schema
        
        assertion_results, judge_latency_ms = await judge.judge_step_assertions(
            step_info, final_response, context
        )
        llm_judged = True
        
        print(f"\n📊 断言判断结果 (耗时: {judge_latency_ms:.0f}ms):")
        for ar in assertion_results:
            status = "✅ 通过" if ar.passed else "❌ 失败"
            confidence_str = f"[置信度: {ar.confidence:.0%}]" if ar.confidence > 0 else ""
            print(f"   {status} {ar.assertion_id}: {ar.content[:50]}... {confidence_str}")
    
    return StepResult(
        step_id=step_id,
        step_title=step_title,
        status='success' if success else 'failed',
        response=final_response,
        error=final_error,
        latency_ms=final_latency,
        retry_count=attempt if success else MAX_RETRIES,
        expected_failure=False,
        token_usage=token_usage,
        cache_stats=cache_stats,
        session_id=effective_session_id,
        assertion_results=assertion_results,
        llm_judged=llm_judged,
        judge_model=judge.model if judge else "",
        judge_latency_ms=judge_latency_ms
    )


def _classify_error(error_msg: str) -> str:
    """分类错误类型，用于重试提示词"""
    if not error_msg:
        return "未知错误"
    
    error_lower = error_msg.lower()
    
    if any(kw in error_lower for kw in ['timeout', 'abort', 'connection', 'reset', 'closed', 'websocket']):
        return "网络连接中断或服务暂时不可用"
    elif any(kw in error_lower for kw in ['rate limit', 'too many requests', '429']):
        return "API 速率限制"
    elif any(kw in error_lower for kw in ['gateway', 'gateway closed', '1006']):
        return "Gateway 连接异常"
    elif any(kw in error_lower for kw in ['not found', '404', 'invalid']):
        return "资源不存在"
    else:
        return "执行异常"

def _generate_retry_prompt(original_input: str, error_type: str, attempt: int, 
                           step_title: str = "", max_retries: int = 2) -> str:
    """
    智能生成重试提示词 - 核心改进：根据重试次数分层处理
    
    策略：
    - 第1次重试（attempt=1）：假设Agent已收到原输入但响应丢失，使用简洁"继续"提示
    - 第2次重试（attempt=2）：携带任务摘要，帮助Agent恢复上下文
    - 针对不同错误类型调整提示词语气
    """
    
    # 获取任务摘要（前150字符，避免过长）
    task_summary = original_input[:150] + "..." if len(original_input) > 150 else original_input
    
    if attempt == 1:
        # 第一次重试：简洁提示，假设Agent已收到原输入但响应未返回
        if any(kw in error_type for kw in ["网络", "超时", "websocket", "connection", "closed"]):
            return """【继续执行】
⚠️ 网络中断，刚才的任务响应丢失。
你之前已收到任务要求，请**直接继续执行刚才的任务**，从断点处输出结果即可。
不要重复确认，直接输出结果。"""
        
        elif any(kw in error_type for kw in ["速率限制", "API", "rate limit", "429"]):
            return """【继续执行】
⚠️ 服务速率限制已解除。
请**继续执行刚才的任务**（你已收到原始要求），直接输出结果，无需重复确认。"""
        
        else:
            return """【继续执行】
⚠️ 执行中断，请**继续执行刚才的任务**。直接继续，无需重新开始。
任务摘要：""" + task_summary + "\"\"\""
    
    elif attempt >= 2:
        # 第二次及以后：携带精简摘要，帮助恢复上下文
        return f"""【任务恢复】
⚠️ 多次中断，请基于以下摘要继续完成任务：
摘要：{task_summary}
从上次中断处继续，输出剩余内容。"""
    
    return original_input

async def _smart_delay(error_type: str, attempt: int):
    """根据错误类型智能等待 - 使用指数退避策略"""
    if any(kw in error_type for kw in ["速率限制", "API", "rate limit"]):
        delay = min(2 ** attempt, 8)  # 指数退避：2, 4, 8秒
        print(f"   ⏱️  API限制，等待{delay}秒后重试...")
        await asyncio.sleep(delay)
    elif any(kw in error_type for kw in ["网络", "超时", "websocket", "connection"]):
        delay = min(1 * attempt, 3)  # 线性退避：1, 2, 3秒
        print(f"   ⏱️  网络问题，等待{delay}秒后重试...")
        await asyncio.sleep(delay)
    else:
        await asyncio.sleep(0.5)

def _clean_continuation_ack(response: str) -> str:
    """清理Agent对'继续执行'提示的确认前缀 - 增强版"""
    if not response:
        return response
    
    # 扩展的确认模式列表（支持中文和英文）
    ack_patterns = [
        # 中文确认模式（更全面的匹配）
        r'^[【\\[]?(系统)?提示[】\\]]?\\s*[-—]?\\s*',  # 【系统提示】前缀
        r'^理解[，！。、]?\\s*继续执行[。！.。]*\\s*',
        r'^收到[，！。、]?\\s*继续执行[。！.。]*\\s*',
        r'^明白[，！。、]?\\s*继续执行[。！.。]*\\s*',
        r'^好的[，！。、]?\\s*继续执行[。！.。]*\\s*',
        r'^确认[，！。、]?\\s*继续执行[。！.。]*\\s*',
        r'^遵命[，！。、]?\\s*继续执行[。！.。]*\\s*',
        r'^立即[，！。、]?\\s*继续执行[。！.。]*\\s*',
        r'^正在[，！。、]?\\s*继续执行[。！.。]*\\s*',
        r'^马上[，！。、]?\\s*继续执行[。！.。]*\\s*',
        r'^(?:好的|收到|明白|理解|确认|遵命)[，！。、]*\\s*',  # 单独确认词
        r'^我会继续[，！。]*\\s*',
        r'^现在开始[，！。]*\\s*',
        
        # 英文确认模式
        r'^Understood[.,!]*\\s*',
        r'^Roger[.,!]*\\s*',
        r'^Acknowledged[.,!]*\\s*',
        r'^Continuing[.,!]*\\s*',
        r'^Proceeding[.,!]*\\s*',
        r'^Got it[.,!]*\\s*',
        r'^OK[.,!]*\\s*',
        r'^Okay[.,!]*\\s*',
        r'^Will do[.,!]*\\s*',
        r'^On it[.,!]*\\s*',
        
        # 系统标签清理
        r'^【[^】]*】\\s*',
        r'^\\[[^\\]]*\\]\\s*',
    ]
    
    cleaned = response
    for pattern in ack_patterns:
        cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE | re.MULTILINE)
    
    # 清理可能的空行前缀和多余空白
    cleaned = cleaned.strip()
    
    # 如果清理后为空，返回原响应（避免误清理导致数据丢失）
    if not cleaned:
        return response
    
    return cleaned

def init_conversation_and_json_file(case_id: str, mode: str, info: Dict, session_id: str,
                                    profile: Optional[str] = None, 
                                    ws_manager: Optional[WorkspaceManager] = None,
                                    test_mode: str = "online") -> Tuple[Path, Any, Path, Dict]:
    """
    初始化对话记录文件和JSON结果文件
    """
    import io
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 构建文件名标识
    profile_suffix = f"_{profile}" if profile else ""
    workspace_suffix = ""
    if ws_manager and ws_manager.mode == "dynamic" and ws_manager.current_workspace:
        workspace_name = ws_manager.current_workspace.name
        workspace_suffix = f"_{workspace_name.replace(case_id + '_', '')}"
    
    conversation_file = CONVERSATIONS_DIR / mode / f"CASE_{case_id}{profile_suffix}{workspace_suffix}_{mode}_auto_{timestamp}.md"
    json_file = conversation_file.with_suffix('.json')

    # 确保目录存在
    CONVERSATIONS_DIR.mkdir(parents=True, exist_ok=True)
    (CONVERSATIONS_DIR / mode).mkdir(exist_ok=True)

    # 使用 StringIO 构建 Markdown 头部内容
    md_buffer = io.StringIO()
    
    # 构建文件头
    md_buffer.write(f"# CASE_{case_id} 测试执行报告 [{mode}模式]")
    if profile:
        md_buffer.write(f" [Profile: {profile}]")
    md_buffer.write(f" [{test_mode}测试手册]")
    md_buffer.write("\n\n")
    
    # 元信息列表（避免多次 write）
    metadata_lines = [
        f"- **案例名称**: {info.get('name', 'Unknown')}",
        f"- **测试用户**: {info.get('user', 'Unknown')}",
        f"- **Agent池**: {', '.join(info.get('agents', []))}",
        f"- **Session ID**: `{session_id}`",
        f"- **测试手册模式**: `{test_mode}`",
    ]
    
    if profile:
        metadata_lines.append(f"- **OpenClaw Profile**: `{profile}`")
    
    if ws_manager:
        metadata_lines.extend([
            f"- **Workspace模式**: `{ws_manager.mode}`",
            f"- **Workspace路径**: `{ws_manager.current_workspace}`",
            "- **Agent Workspaces**:",
        ])
        for agent, path in ws_manager.agent_workspaces.items():
            metadata_lines.append(f"  - {agent}: `{path}`")
    
    metadata_lines.extend([
        f"- **执行时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **数据文件**: [{json_file.name}]({json_file.name})",
        "",
        "---",
        "",
    ])
    
    md_buffer.write('\n'.join(metadata_lines))

    # 一次性写入文件
    file_handle = open(conversation_file, 'w', encoding='utf-8')
    file_handle.write(md_buffer.getvalue())
    file_handle.flush()

    # 初始化 JSON 文件结构
    json_data = {
        'case_id': case_id,
        'case_name': info.get('name', 'Unknown'),
        'user': info.get('user', 'Unknown'),
        'mode': mode,
        'profile': profile,
        'test_mode': test_mode,
        'workspace_mode': ws_manager.mode if ws_manager else None,
        'workspace_info': ws_manager.get_workspace_info() if ws_manager else None,
        'session_id': session_id,
        'timestamp': timestamp,
        'start_time': datetime.now().isoformat(),
        'summary': {
            'total': 0,
            'success': 0,
            'skipped': 0,
            'failed': 0,
            'pass_rate': 0,
            'llm_judgment': {
                'enabled': False,
                'total_assertions': 0,
                'passed_assertions': 0,
                'failed_assertions': 0,
            }
        },
        'results': [],
    }

    # 写入初始JSON文件
    with open(json_file, 'w', encoding='utf-8') as jf:
        json.dump(json_data, jf, indent=2, ensure_ascii=False)

    return conversation_file, file_handle, json_file, json_data


def append_step_to_file(file_handle: Any, session_key: str, session_title: str, 
                        step: Dict, result: StepResult) -> None:
    step_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    assertions = step.get('assertions', [])
    
    # 预定义状态映射
    status_icons = {
        'success': ("✅", "执行成功"),
        'skipped': ("⏭️", "已跳过"),
        'failed': ("❌", "执行失败")
    }
    status_icon, status_text = status_icons.get(result.status, ("❓", "未知"))
    
    # 计算断言统计
    if result.llm_judged and result.assertion_results:
        passed_count = sum(1 for ar in result.assertion_results if ar.passed)
        failed_count = len(result.assertion_results) - passed_count
        assertion_summary = f"通过 {passed_count} / 失败 {failed_count} / 总计 {len(result.assertion_results)}"
    else:
        assertion_summary = f"{len(assertions)} 个待验证"

    # 使用列表收集所有内容（避免频繁字符串拼接）
    buffer = []
    
    # 步骤标题和总结表格
    buffer.extend([
        f"## Step {step['id']} - {step['title']}\n\n",
        "### 📊 执行总结\n\n",
        "| 指标 | 结果 |\n",
        "|------|------|\n",
        f"| 执行状态 | {status_icon} {status_text} |\n",
        f"| 完成时间 | {step_time} |\n",
        f"| 响应延迟 | {result.latency_ms:.0f} ms |\n",
        f"| Token使用 | 输入 {result.token_usage['input']} / 输出 {result.token_usage['output']} / 总计 {result.token_usage['total']} |\n",
        f"| 断言情况 | {assertion_summary} |\n"
    ])
    
    # 错误信息（如果有）
    if result.status == 'failed' and result.error:
        error_msg = result.error[:80] + "..." if len(result.error) > 80 else result.error
        buffer.append(f"| ⚠️ 错误 | {error_msg} |\n")
    
    # LLM 判断模型信息
    if result.llm_judged:
        buffer.append(f"| 🤖 判断模型 | {result.judge_model} ({result.judge_latency_ms:.0f}ms) |\n")
    
    buffer.append("\n")
    
    # 用户输入（使用 details 折叠）
    user_input = step.get('user_input', '')
    if user_input:
        display_input = user_input[:1500] + "\n... [截断]" if len(user_input) > 1500 else user_input
        buffer.extend([
            f"<details>\n<summary>📝 查看用户输入 ({len(user_input)} 字符)</summary>\n\n",
            "```text\n",
            display_input,
            "\n```\n\n",
            f"</details>\n\n"
        ])
    
    # Agent 响应（使用 details 折叠）
    response_len = len(result.response) if result.response else 0
    buffer.append(f"<details>\n<summary>🤖 查看Agent响应 ({response_len} 字符)</summary>\n\n")
    
    if result.response:
        display_response = result.response[:2000] + "\n\n... [响应过长已截断，完整内容见JSON文件]" if len(result.response) > 2000 else result.response
        buffer.extend([
            "### 🤖 Agent 响应\n\n",
            "```text\n",
            display_response,
            "\n```\n\n"
        ])
    else:
        buffer.append("> ⚠️ 无响应内容\n\n")
    
    buffer.append(f"</details>\n\n")
    
    # 断言详情（如果有 LLM 判断结果）
    if result.llm_judged and result.assertion_results:
        buffer.extend([
            "### 🔍 断言判断详情\n\n",
            "| 断言 | 结果 | 置信度 | 说明 |\n",
            "|------|------|--------|------|\n"
        ])
        
        for ar in result.assertion_results:
            icon = "✅" if ar.passed else "❌"
            conf = f"{ar.confidence:.0%}" if ar.confidence > 0 else "-"
            reason = ar.reasoning[:50] + "..." if len(ar.reasoning) > 50 else ar.reasoning
            buffer.append(f"| **{ar.assertion_id}** | {icon} {'通过' if ar.passed else '失败'} | {conf} | {reason} |\n")
        
        buffer.append("\n")
        
        # 失败断言详情（如果有）
        failed = [ar for ar in result.assertion_results if not ar.passed]
        if failed:
            buffer.append(f"<details>\n<summary>❌ 查看失败断言详情（共{len(failed)}个）</summary>\n\n")
            for ar in failed:
                buffer.extend([
                    f"- **{ar.assertion_id}**: {ar.content}\n",
                    f"  - 预期: {ar.expected}\n",
                    f"  - 判断: {ar.reasoning}\n"
                ])
                if ar.extracted_evidence:
                    evidence = ar.extracted_evidence[:200] + "..." if len(ar.extracted_evidence) > 200 else ar.extracted_evidence
                    buffer.append(f"  - 证据: `{evidence}`\n")
            buffer.append("\n</details>\n\n")
    
    elif assertions:
        # 无 LLM 判断时显示原始断言列表
        buffer.append("### 📝 待验证断言\n\n")
        for assertion in assertions:
            buffer.extend([
                f"- [ ] **{assertion['id']}**: {assertion['content']}\n",
                f"  - 预期: {assertion['expected']}\n"
            ])
        buffer.append("\n")
    
    # 分隔线
    buffer.append("---\n\n")
    
    # 一次性写入所有内容
    file_handle.write(''.join(buffer))
    file_handle.flush()


def append_step_to_json(json_file, json_data, result):
    """追加步骤到JSON文件（增量写入）（保持不变）"""
    # 将StepResult转换为可序列化的字典
    result_dict = {
        'step_id': result.step_id,
        'step_title': result.step_title,
        'status': result.status,
        'response': result.response,
        'error': result.error,
        'latency_ms': result.latency_ms,
        'token_usage': result.token_usage,
        'cache_stats': result.cache_stats,
        'session_id': result.session_id,
        'session_key': result.session_key,
        'session_title': result.session_title,
        'llm_judged': result.llm_judged,
        'judge_model': result.judge_model,
        'judge_latency_ms': result.judge_latency_ms,
        'assertion_results': [
            {
                'assertion_id': ar.assertion_id,
                'content': ar.content,
                'expected': ar.expected,
                'passed': ar.passed,
                'reasoning': ar.reasoning,
                'confidence': ar.confidence,
                'extracted_evidence': ar.extracted_evidence
            }
            for ar in result.assertion_results
        ]
    }
    
    json_data['results'].append(result_dict)

    # 更新summary的实时统计
    json_data['summary']['total'] = len(json_data['results'])
    json_data['summary']['success'] = len([r for r in json_data['results'] if r['status'] == 'success'])
    json_data['summary']['skipped'] = len([r for r in json_data['results'] if r['status'] == 'skipped'])
    json_data['summary']['failed'] = len([r for r in json_data['results'] if r['status'] == 'failed'])

    total = json_data['summary']['total']
    success = json_data['summary']['success']
    json_data['summary']['pass_rate'] = (success / total * 100) if total > 0 else 0

    # 写入文件（覆盖整个文件）
    with open(json_file, 'w', encoding='utf-8') as jf:
        json.dump(json_data, jf, indent=2, ensure_ascii=False)


def append_summary_to_file(file_handle, results):
    """将总结部分追加到对话记录文件（保持不变）"""
    # 统计执行结果
    total = len(results)
    success_count = len([r for r in results if r.status == 'success'])
    skipped_count = len([r for r in results if r.status == 'skipped'])
    failed_count = len([r for r in results if r.status == 'failed'])

    # 计算平均延迟
    latencies = [r.latency_ms for r in results if r.status == 'success']
    avg_latency = sum(latencies) / len(latencies) if latencies else 0

    file_handle.write("## 📊 测试总结\n\n")
    
    file_handle.write("| 指标 | 数值 |\n")
    file_handle.write("|------|------|\n")
    file_handle.write(f"| 总步骤数 | {total} |\n")
    file_handle.write(f"| 成功 | {success_count} ✅ |\n")
    file_handle.write(f"| 跳过 | {skipped_count} |\n")
    file_handle.write(f"| 失败 | {failed_count} {'❌' if failed_count > 0 else ''} |\n")
    pass_rate = (success_count / total * 100) if total > 0 else 0
    file_handle.write(f"| 通过率 | {pass_rate:.1f}% |\n")
    file_handle.write(f"| 平均延迟 | {avg_latency:.0f} ms |\n\n")

    # 计算Token使用统计
    total_tokens_input = sum([r.token_usage['input'] for r in results if r.status == 'success'])
    total_tokens_output = sum([r.token_usage['output'] for r in results if r.status == 'success'])
    total_tokens = total_tokens_input + total_tokens_output

    file_handle.write("### Token使用统计\n\n")
    file_handle.write(f"- 总输入Token: {total_tokens_input}\n")
    file_handle.write(f"- 总输出Token: {total_tokens_output}\n")
    file_handle.write(f"- 总计: {total_tokens}\n\n")

    # Cache统计
    total_cache_read = sum([r.cache_stats['cache_read'] for r in results if r.status == 'success'])
    total_cache_write = sum([r.cache_stats['cache_write'] for r in results if r.status == 'success'])
    total_cache_hits = total_cache_read + total_cache_write

    file_handle.write("### Cache统计\n\n")
    file_handle.write(f"- Cache读: {total_cache_read}\n")
    file_handle.write(f"- Cache写: {total_cache_write}\n")
    file_handle.write(f"- Cache命中: {total_cache_hits}\n\n")

    # LLM判断统计
    llm_judged_results = [r for r in results if r.llm_judged]
    if llm_judged_results:
        all_ar = [ar for r in llm_judged_results for ar in r.assertion_results]
        passed_ar = len([ar for ar in all_ar if ar.passed])
        
        file_handle.write("### 🤖 LLM断言判断统计\n\n")
        file_handle.write(f"- 已判断步骤: {len(llm_judged_results)}/{total}\n")
        file_handle.write(f"- 总断言数: {len(all_ar)}\n")
        file_handle.write(f"- 断言通过: {passed_ar} ({passed_ar/len(all_ar)*100:.1f}%)\n")
        file_handle.write(f"- 断言失败: {len(all_ar) - passed_ar}\n\n")

    file_handle.write("---\n")
    file_handle.write(f"\n**测试完成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")


def finalize_json_file(json_file, json_data, results, info, session_id):
    """最终更新JSON文件（测试完成后）（保持不变）"""
    total = len(results)
    success_count = len([r for r in results if r.status == 'success'])
    skipped_count = len([r for r in results if r.status == 'skipped'])
    failed_count = len([r for r in results if r.status == 'failed'])

    latencies = [r.latency_ms for r in results if r.status == 'success']
    avg_latency = sum(latencies) / len(latencies) if latencies else 0

    json_data['summary']['total'] = total
    json_data['summary']['success'] = success_count
    json_data['summary']['skipped'] = skipped_count
    json_data['summary']['failed'] = failed_count
    json_data['summary']['pass_rate'] = (success_count / total * 100) if total > 0 else 0
    json_data['summary']['avg_latency_ms'] = avg_latency

    total_tokens_input = sum([r.token_usage['input'] for r in results if r.status == 'success'])
    total_tokens_output = sum([r.token_usage['output'] for r in results if r.status == 'success'])
    json_data['summary']['total_tokens_input'] = total_tokens_input
    json_data['summary']['total_tokens_output'] = total_tokens_output
    json_data['summary']['total_tokens'] = total_tokens_input + total_tokens_output

    total_cache_read = sum([r.cache_stats['cache_read'] for r in results if r.status == 'success'])
    total_cache_write = sum([r.cache_stats['cache_write'] for r in results if r.status == 'success'])
    json_data['summary']['total_cache_read'] = total_cache_read
    json_data['summary']['total_cache_write'] = total_cache_write
    json_data['summary']['total_cache_hits'] = total_cache_read + total_cache_write

    # 最终更新LLM判断统计
    llm_judged_results = [r for r in results if r.llm_judged]
    if llm_judged_results:
        judgment_stats = json_data['summary']['llm_judgment']
        judgment_stats['enabled'] = True
        judgment_stats['total_assertions'] = sum(len(r.assertion_results) for r in llm_judged_results)
        judgment_stats['passed_assertions'] = sum(sum(1 for ar in r.assertion_results if ar.passed) for r in llm_judged_results)
        judgment_stats['failed_assertions'] = judgment_stats['total_assertions'] - judgment_stats['passed_assertions']

    with open(json_file, 'w', encoding='utf-8') as jf:
        json.dump(json_data, jf, indent=2, ensure_ascii=False)


async def run_test_async(case_id, mode, auto=False, judge=None, profile=None, 
                        workspace_base="./test_workspaces", workspace_mode="dynamic", 
                        workspace_cleanup=False, workspace_keep=5, timeline_manager=None,
                        test_mode: str = "online"):
    """异步执行测试（支持Workspace管理和动态agent配置）
    
    Args:
        case_id: 测试用例ID
        mode: 测试模式 (baseline/openviking)
        auto: 是否自动执行
        judge: LLM判断器
        profile: OpenClaw profile
        workspace_base: Workspace基础路径
        workspace_mode: Workspace模式 (static/dynamic)
        workspace_cleanup: 是否清理旧workspace
        workspace_keep: 保留workspace数量
        timeline_manager: 时间线管理器
        test_mode: 测试手册模式 ("online" 或 "offline")
    """
    # 1. 从测试手册动态提取环境配置
    print(f"\n🔍 从测试手册提取环境配置...")
    env_config = extract_environment_config(case_id, test_mode)
    
    # 2. 获取基础信息（合并默认配置和动态配置）
    base_info = CASE_INFO.get(case_id, {})
    info = {
        **base_info,
        "user": env_config.get("test_user", base_info.get("user", "Unknown")),
        "agents": env_config.get("agents", base_info.get("agents", ["main"]))
    }
    
    agents = info.get("agents", ["main"])
    
    print(f"✅ 动态配置加载完成:")
    print(f"   - 测试用户: {info['user']}")
    print(f"   - Agent 列表: {', '.join(agents)}")
    print(f"   - Agent Pool: {', '.join(env_config.get('agent_pool', []))}")
    
    # 初始化WorkspaceManager
    ws_manager = WorkspaceManager(
        base_path=workspace_base,
        mode=workspace_mode
    )
    
    # 创建测试workspace
    case_workspace = ws_manager.initialize_case(case_id, agents)
    print(f"\n📁 测试工作区: {case_workspace}")
    
    # 在session_id中记录workspace路径，便于追溯
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    uuid_short = str(uuid.uuid4())[:8]
    session_id = f"CASE_{case_id}_{mode}_{timestamp}_{uuid_short}"

    print(f"\n{'='*60}")
    print(f"🚀 开始执行 CASE_{case_id} [{mode}模式]")
    if profile:
        print(f"🖥️  OpenClaw Profile: {profile}")
    print(f"📁 Workspace模式: {workspace_mode}")
    print(f"🔑 Session ID: {session_id}")
    print(f"{'='*60}")
    print(f"案例名称: {info.get('name', 'Unknown')}")
    print(f"测试用户: {info.get('user', 'Unknown')}")
    print(f"Agents: {', '.join(info.get('agents', []))}")

    # 显示测试模式
    print(f"📖 测试手册模式: {test_mode}")
    print(f"📖 测试手册路径: {get_manual_path(case_id, test_mode)}")

    # 提取记忆命名空间规范
    print(f"\n🔍 提取记忆命名空间规范...")
    memory_schema = extract_memory_schema(case_id, test_mode)

    # 提取步骤（传递动态环境配置）
    sessions = extract_steps_from_manual(case_id, test_mode, timeline_manager, env_config)
    if not sessions:
        print("❌ 错误: 无法提取测试步骤，请检查测试手册格式")
        return False

    total_steps = sum(len(s['steps']) for s in sessions.values())
    print(f"\n📋 提取到 {total_steps} 个测试步骤")

    # 预创建测试所需的所有 Agents（确保记忆空间初始化前 Agents 已存在）
    if agents:
        agent_creation_results = ensure_agents_created(
            agents=agents, 
            profile=profile, 
            ws_manager=ws_manager
        )
        
        # 如果所有 Agents 都创建失败，记录警告但继续测试
        if not any(agent_creation_results.values()):
            print("⚠️  警告: 所有 Agents 创建失败，记忆初始化可能也会失败")
    
    # 初始化记忆命名空间（向所有 Agent 发送初始化消息）
    if auto and memory_schema and agents:
        print(f"\n{'='*60}")
        print(f"🔧 初始化记忆命名空间规范")
        print(f"{'='*60}")

        for agent_id in agents:
            success, _, error = initialize_memory_namespace(
                agent_id, memory_schema, case_id, session_id, profile=profile, ws_manager=ws_manager
            )
            if not success:
                print(f"⚠️  警告: {agent_id} 初始化失败，但将继续测试")

        print(f"\n✅ 记忆命名空间初始化完成")

    # 获取默认 agent（第一个）
    default_agent = info.get('agents', ['main'])[0] if info else 'main'

    # 执行步骤
    results = []

    # Auto模式：初始化对话记录文件和JSON文件（增量写入）
    if auto:
        conversation_file, file_handle, json_file, json_data = init_conversation_and_json_file(
            case_id, mode, info, session_id, profile=profile, ws_manager=ws_manager, test_mode=test_mode
        )
    else:
        conversation_file = None
        file_handle = None
        json_file = None
        json_data = None

    for session_key, session_data in sessions.items():
        print(f"\n{'='*60}")
        print(f"📝 {session_key}: {session_data['title']}")
        print(f"{'='*60}")

        for step in session_data['steps']:
            try:
                if auto:
                    # 自动执行（传递session_id、profile和ws_manager）
                    result = await execute_step_with_judgment(
                        step_info=step,
                        mode=mode,
                        default_agent=default_agent,
                        session_id=session_id,
                        judge=judge,
                        memory_schema=memory_schema,
                        profile=profile,
                        ws_manager=ws_manager
                    )
                    
                    # 将step信息也保存到result中，用于生成对话记录
                    result.session_key = session_key
                    result.session_title = session_data['title']
                    results.append(result)

                    if result.status == 'success':
                        print(f"✅ 成功")
                    elif result.status == 'skipped':
                        print(f"⏭️  跳过")
                    else:
                        print(f"❌ 失败: {result.error}")

                    # 立即写入当前步骤到文件（MD和JSON）
                    if file_handle and json_data:
                        append_step_to_file(file_handle, session_key, session_data['title'], step, result)
                        append_step_to_json(json_file, json_data, result)
                        file_handle.flush()

                    # 即使失败或跳过，也继续执行
                    continue
                else:
                    # 手动模式
                    print(f"\n### Step {step['id']} - {step['title']}")
                    print(f"用户输入:\n{step['user_input'][:200]}...")
                    print(f"\n请在Agent中手动执行此步骤")

            except Exception as e:
                print(f"❌ Step {step['id']} 异常: {str(e)}")
                # 即使异常，也继续执行
                error_result = StepResult(
                    step_id=step['id'],
                    step_title=step['title'],
                    status='failed',
                    response='',
                    error=f'Exception: {str(e)}',
                    expected_failure=False,
                    session_id=session_id,
                    session_key=session_key,
                    session_title=session_data['title'],
                    latency_ms=0,
                    retry_count=0,
                    token_usage={'input': 0, 'output': 0, 'total': 0},
                    cache_stats={'cache_read': 0, 'cache_write': 0},
                    assertion_results=[],
                    llm_judged=False
                )
                results.append(error_result)

                # 立即写入当前步骤到文件
                if file_handle and json_data:
                    append_step_to_file(file_handle, session_key, session_data['title'], step, error_result)
                    append_step_to_json(json_file, json_data, error_result)
                    file_handle.flush()

                continue

    # 关闭文件句柄
    if file_handle:
        # 写入总结部分
        append_summary_to_file(file_handle, results)
        file_handle.close()
        print(f"\n✅ 对话记录文件已创建: {conversation_file}")
        print(f"   已自动填充 {len(results)} 个步骤的交互记录")

    if json_file and json_data:
        # 更新JSON文件的summary
        finalize_json_file(json_file, json_data, results, info, session_id)
        print(f"✅ 结果文件已保存: {json_file}")
        print(f"   包含 {len(results)} 个步骤的详细结果")

    # 清理旧workspace（如果启用）
    if workspace_cleanup and workspace_mode == "dynamic":
        print(f"\n🧹 清理旧workspace（保留最近{workspace_keep}个）...")
        ws_manager.cleanup(case_id, keep_last=workspace_keep)
    
    # 打印workspace信息
    print(f"\n📁 本次测试Workspace信息:")
    print(f"   根目录: {ws_manager.base_path}")
    print(f"   当前: {ws_manager.current_workspace}")
    print(f"   Latest链接: {ws_manager.base_path / 'latest' / case_id}")

    return True


def run_test(case_id, mode, auto=False, judge=None, profile=None, 
             workspace_base="./test_workspaces", workspace_mode="dynamic",
             workspace_cleanup=False, workspace_keep=5, timeline_manager=None,
             test_mode: str = "online"):
    """同步包装器用于运行异步测试"""
    return asyncio.run(run_test_async(case_id, mode, auto, judge, profile, 
                                      workspace_base, workspace_mode, 
                                      workspace_cleanup, workspace_keep, timeline_manager,
                                      test_mode))


async def run_all_tests_async(mode, auto=False, judge=None, profile=None,
                              workspace_base="./test_workspaces", workspace_mode="dynamic",
                              workspace_cleanup=False, workspace_keep=5, timeline_manager=None,
                              test_mode: str = "online"):
    """异步执行所有测试案例（支持--profile参数）"""
    print(f"\n{'='*60}")
    print(f"🚀 开始执行所有测试案例 [{mode}模式]")
    print(f"📖 测试手册模式: {test_mode}")
    if profile:
        print(f"🖥️  OpenClaw Profile: {profile}")
    if judge:
        print(f"🤖 LLM断言判断已启用 (模型: {judge.model})")
    print(f"📁 Workspace模式: {workspace_mode}")
    print(f"{'='*60}")

    for case_id in ["001", "002", "003", "004", "005"]:
        print(f"\n📋 处理 CASE_{case_id}...")
        await run_test_async(case_id, mode, auto, judge, profile, 
                            workspace_base, workspace_mode, 
                            workspace_cleanup, workspace_keep, timeline_manager,
                            test_mode)
        await asyncio.sleep(2)  # 避免文件名冲突

    print("\n✅ 所有测试案例完成！")


def run_all_tests(mode, auto=False, judge=None, profile=None,
                  workspace_base="./test_workspaces", workspace_mode="dynamic",
                  workspace_cleanup=False, workspace_keep=5, timeline_manager=None,
                  test_mode: str = "online"):
    """同步包装器用于运行所有测试"""
    asyncio.run(run_all_tests_async(mode, auto, judge, profile,
                                   workspace_base, workspace_mode, 
                                   workspace_cleanup, workspace_keep, timeline_manager,
                                   test_mode))


def list_cases():
    """列出所有测试案例"""
    print("\n📋 可用的测试案例:")
    print("=" * 60)

    for case_id, base_info in CASE_INFO.items():
        print(f"\nCASE_{case_id}: {base_info['name']}")
        
        # 显示 Online 模式配置
        print(f"\n  📖 Online 模式:")
        online_env = extract_environment_config(case_id, "online")
        print(f"    - 用户: {online_env.get('test_user', 'N/A')}")
        print(f"    - Agents: {', '.join(online_env.get('agents', []))}")
        print(f"    - 手册: {base_info.get('online_manual', 'N/A')}")
        
        # 显示 Offline 模式配置
        print(f"\n  🔌 Offline 模式:")
        offline_env = extract_environment_config(case_id, "offline")
        print(f"    - 用户: {offline_env.get('test_user', 'N/A')}")
        print(f"    - Agents: {', '.join(offline_env.get('agents', []))}")
        print(f"    - 手册: {base_info.get('offline_manual', 'N/A')}")
        print(f"    - 数据: {base_info.get('data', 'N/A')}")

    print("\n" + "=" * 60)
    print("\n💡 功能特性:")
    print("  - ✅ 动态 Agent 配置：自动从测试手册提取 Agent_Pool 和 Test_User")
    print("  - ✅ 双模式支持：Online（需要技能+联网）和 Offline（无技能+无联网）")
    print("  - ✅ 智能名称匹配：支持驼峰命名（CreativeAgent）和连字符命名（creative-agent）")

    print("\n可用的测试模式:")
    print("  - baseline: 原生 OpenClaw 记忆模式")
    print("  - openviking: OpenViking 记忆插件模式")

    print("\n测试手册模式:")
    print("  --test-mode online: 使用在线测试手册（需要技能+联网，默认）")
    print("  --test-mode offline: 使用离线测试手册（无技能+无联网，使用本地知识库）")

    print("\n执行选项:")
    print("  --auto: 自动执行测试（推荐）")
    print("  --judge: 启用LLM自动断言判断")
    print("  --judge-model: 指定判断模型 (默认: gpt-4o-mini)")
    print("  --profile: 指定OpenClaw profile (如: main, rescue)")
    print("\nWorkspace选项:")
    print("  --workspace-base: 测试隔离区根目录 (默认: ./test_workspaces)")
    print("  --workspace-mode: static(固定编号，用于调试) 或 dynamic(时间戳，用于CI)")
    print("  --workspace-cleanup: 测试结束后清理旧workspace")
    print("  --workspace-keep: 保留最近N个workspace（默认: 5）")


def main():
    parser = argparse.ArgumentParser(
        description='OpenClaw 测试执行和交互记录工具 (v7.0 - 支持Online/Offline测试手册模式)'
    )
    parser.add_argument('--case', type=str, help='测试案例 ID (001-005)')
    parser.add_argument('--mode', type=str, choices=['baseline', 'openviking'],
                        help='测试模式 (baseline 或 openviking)')
    parser.add_argument('--all', action='store_true', help='执行所有测试案例')
    parser.add_argument('--auto', action='store_true', help='自动执行测试（推荐）')
    
    # 测试手册模式参数
    parser.add_argument('--test-mode', type=str, choices=['online', 'offline'],
                        default='online',
                        help='测试手册模式: online(需要技能+联网) 或 offline(无技能+无联网) (默认: online)')
    
    # Profile参数
    parser.add_argument('--profile', type=str, default=None,
                        help='指定OpenClaw profile，用于隔离多个Gateway实例 (如: main, rescue)')
    
    # Workspace管理参数
    parser.add_argument('--workspace-base', type=str, default='./test_workspaces',
                        help='测试隔离区根目录 (默认: ./test_workspaces)')
    parser.add_argument('--workspace-mode', type=str, choices=['static', 'dynamic'], 
                        default='dynamic',
                        help='workspace模式: static(固定编号，用于调试) 或 dynamic(时间戳，用于CI)')
    parser.add_argument('--workspace-cleanup', action='store_true',
                        help='测试结束后清理旧workspace（仅dynamic模式）')
    parser.add_argument('--workspace-keep', type=int, default=5,
                        help='保留最近N个workspace（默认: 5）')
    
    # LLM断言判断相关参数
    parser.add_argument('--judge', action='store_true', help='启用LLM自动断言判断')
    parser.add_argument('--judge-model', type=str, default='gpt-4o-mini',
                        help='用于断言判断的LLM模型 (默认: gpt-4o-mini)')
    parser.add_argument('--judge-base-url', type=str, default=None,
                        help='LLM API基础URL (或设置OPENAI_BASE_URL环境变量)')
    parser.add_argument('--judge-token', type=str, default=None,
                        help='LLM API密钥 (或设置OPENAI_API_KEY环境变量)')
    
    # 时间线参数
    parser.add_argument('--base-date', type=str, default=None,
                        help='基准日期 (YYYY-MM-DD)，默认今天')
    parser.add_argument('--timeline-preview', action='store_true',
                        help='仅预览时间线替换效果，不执行测试')
    parser.add_argument('--no-timeline', action='store_true',
                        help='禁用时间线管理功能')
    
    parser.add_argument('--list', action='store_true', help='列出所有测试案例')

    args = parser.parse_args()
    
    # 初始化时间线管理器
    timeline_manager = None
    if TIMELINE_AVAILABLE and not args.no_timeline:
        try:
            timeline_manager = TimelineManager(
                base_date=args.base_date,
                test_cases_dir=str(TEST_CASES_DIR)
            )
            print(f"✅ 时间线管理器已初始化")
        except Exception as e:
            print(f"⚠️  时间线管理器初始化失败: {e}")
            timeline_manager = None
    
    # 时间线预览模式
    if args.timeline_preview:
        if not args.case:
            print("❌ 错误: --timeline-preview 需要 --case 参数")
            return
        
        if not timeline_manager:
            print("❌ 错误: 时间线管理器不可用")
            return
        
        timeline_manager.preview_case(args.case)
        return

    # 创建目录
    CONVERSATIONS_DIR.mkdir(parents=True, exist_ok=True)
    (CONVERSATIONS_DIR / "baseline").mkdir(exist_ok=True)
    (CONVERSATIONS_DIR / "openviking").mkdir(exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # 初始化LLM判断器（如果启用）
    judge = None
    if args.judge:
        if not OPENAI_AVAILABLE:
            print("❌ 错误: 未安装openai库，无法启用LLM断言判断")
            print("   请运行: pip install openai")
            sys.exit(1)
        
        try:
            judge = LLMJudge(
                base_url=args.judge_base_url,
                api_key=args.judge_token,
                model=args.judge_model
            )
            print(f"✅ LLM断言判断器初始化成功 (模型: {args.judge_model})")
        except Exception as e:
            print(f"❌ LLM断言判断器初始化失败: {e}")
            sys.exit(1)

    # 显示配置信息
    print(f"🖥️  OpenClaw Profile: {args.profile or 'default'}")
    print(f"📖 测试手册模式: {args.test_mode}")
    print(f"📁 Workspace基础路径: {args.workspace_base}")
    print(f"📁 Workspace模式: {args.workspace_mode}")

    if args.list:
        list_cases()
    elif args.all:
        if not args.mode:
            print("❌ 错误: 使用 --all 时必须指定 --mode")
            sys.exit(1)
        run_all_tests(args.mode, auto=args.auto, judge=judge, profile=args.profile,
                     workspace_base=args.workspace_base, workspace_mode=args.workspace_mode,
                     workspace_cleanup=args.workspace_cleanup, workspace_keep=args.workspace_keep,
                     timeline_manager=timeline_manager,
                     test_mode=args.test_mode)
    elif args.case and args.mode:
        success = run_test(args.case, args.mode, auto=args.auto, judge=judge, profile=args.profile,
                          workspace_base=args.workspace_base, workspace_mode=args.workspace_mode,
                          workspace_cleanup=args.workspace_cleanup, workspace_keep=args.workspace_keep,
                          timeline_manager=timeline_manager,
                          test_mode=args.test_mode)
        if not success:
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
