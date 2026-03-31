#!/usr/bin/env python3
"""
OpenClaw 离线断言判断工具 (Offline Assertion Runner)

用于在测试执行完成后，批量对 Agent 回复进行 LLM 断言判断。
支持增量处理、断言缓存、多维度报告生成。

用法:
    # 基础用法：对单个测试结果文件进行断言判断
    python3 offline_assertion_runner.py --input results/CASE_001_baseline_auto_20260317_120000.json
    
    # 指定输出目录和格式
    python3 offline_assertion_runner.py --input results/*.json --output ./assertion_reports --format markdown
    
    # 增量模式：只判断之前失败的断言
    python3 offline_assertion_runner.py --input results/CASE_001.json --incremental
    
    # 使用特定模型并设置置信度阈值
    python3 offline_assertion_runner.py --input results/CASE_001.json --model gpt-4o --confidence-threshold 0.8
    
    # 生成对比报告（对比baseline和openviking模式）
    python3 offline_assertion_runner.py --compare results/CASE_001_baseline.json results/CASE_001_openviking.json
"""

import os
import sys
import json
import argparse
import asyncio
import hashlib
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple, Set
from dataclasses import dataclass, field, asdict
from enum import Enum
import glob
from dotenv import load_dotenv

# 尝试导入OpenAI客户端
try:
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️ 警告: openai库未安装，离线断言功能将不可用")
    print("   安装命令: pip install openai")

# 配置
DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_CONFIDENCE_THRESHOLD = 0.7
MAX_CONCURRENT_JUDGMENTS = 5  # 并发控制，避免限流


class AssertionStatus(Enum):
    """断言状态枚举"""
    PASSED = "passed"
    FAILED = "failed"
    UNJUDGED = "unjudged"
    ERROR = "error"
    SKIPPED = "skipped"


@dataclass
class AssertionDetail:
    """单个断言的详细信息"""
    assertion_id: str
    content: str
    expected: str
    actual_response: str
    status: AssertionStatus
    reasoning: str = ""
    confidence: float = 0.0
    extracted_evidence: str = ""
    judgment_time: str = ""
    model_used: str = ""
    error_message: str = ""
    latency_ms: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'assertion_id': self.assertion_id,
            'content': self.content,
            'expected': self.expected,
            'actual_response': self.actual_response[:500] + "..." if len(self.actual_response) > 500 else self.actual_response,
            'status': self.status.value,
            'reasoning': self.reasoning,
            'confidence': self.confidence,
            'extracted_evidence': self.extracted_evidence,
            'judgment_time': self.judgment_time,
            'model_used': self.model_used,
            'error_message': self.error_message,
            'latency_ms': self.latency_ms
        }


@dataclass
class StepJudgmentResult:
    """单个步骤的判断结果"""
    step_id: str
    step_title: str
    session_key: str
    session_title: str
    user_input: str
    agent_response: str
    status: str  # success, failed, skipped
    assertions: List[AssertionDetail] = field(default_factory=list)
    judgment_summary: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'step_id': self.step_id,
            'step_title': self.step_title,
            'session_key': self.session_key,
            'session_title': self.session_title,
            'user_input': self.user_input[:300] + "..." if len(self.user_input) > 300 else self.user_input,
            'agent_response_preview': self.agent_response[:300] + "..." if len(self.agent_response) > 300 else self.agent_response,
            'step_status': self.status,
            'assertions': [a.to_dict() for a in self.assertions],
            'judgment_summary': self.judgment_summary
        }


@dataclass
class TestCaseJudgmentReport:
    """完整测试用例的判断报告"""
    case_id: str
    case_name: str
    mode: str
    profile: Optional[str]
    original_file: str
    judgment_time: str
    model_used: str
    total_steps: int
    judged_steps: int
    total_assertions: int
    passed_assertions: int
    failed_assertions: int
    error_assertions: int
    unjudged_assertions: int
    overall_pass_rate: float
    step_results: List[StepJudgmentResult] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'metadata': {
                'case_id': self.case_id,
                'case_name': self.case_name,
                'mode': self.mode,
                'profile': self.profile,
                'original_file': self.original_file,
                'judgment_time': self.judgment_time,
                'model_used': self.model_used
            },
            'statistics': {
                'total_steps': self.total_steps,
                'judged_steps': self.judged_steps,
                'total_assertions': self.total_assertions,
                'passed_assertions': self.passed_assertions,
                'failed_assertions': self.failed_assertions,
                'error_assertions': self.error_assertions,
                'unjudged_assertions': self.unjudged_assertions,
                'overall_pass_rate': f"{self.overall_pass_rate:.2%}"
            },
            'step_results': [s.to_dict() for s in self.step_results]
        }


class AssertionCache:
    """断言判断缓存系统，避免重复判断相同内容"""
    
    def __init__(self, cache_dir: Path = Path(".assertion_cache")):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(exist_ok=True)
        self.memory_cache: Dict[str, AssertionDetail] = {}
    
    def _get_cache_key(self, assertion: Dict[str, str], response: str) -> str:
        """生成缓存键（基于断言内容和响应内容的哈希）"""
        content = f"{assertion['id']}:{assertion['content']}:{assertion['expected']}:{response[:1000]}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def get(self, assertion: Dict[str, str], response: str) -> Optional[AssertionDetail]:
        """从缓存获取断言结果"""
        key = self._get_cache_key(assertion, response)
        
        # 先查内存
        if key in self.memory_cache:
            return self.memory_cache[key]
        
        # 再查磁盘
        cache_file = self.cache_dir / f"{key}.json"
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    detail = AssertionDetail(**data)
                    self.memory_cache[key] = detail
                    return detail
            except Exception:
                return None
        return None
    
    def set(self, assertion: Dict[str, str], response: str, detail: AssertionDetail):
        """设置缓存"""
        key = self._get_cache_key(assertion, response)
        self.memory_cache[key] = detail
        
        # 异步写入磁盘（不阻塞主流程）
        cache_file = self.cache_dir / f"{key}.json"
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(detail.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️  缓存写入失败: {e}")


class LLMJudgeEngine:
    """LLM 断言判断引擎（异步批量版）"""
    
    def __init__(self, base_url: Optional[str] = None, api_key: Optional[str] = None, 
                 model: str = DEFAULT_MODEL, semaphore_limit: int = MAX_CONCURRENT_JUDGMENTS):
        if not OPENAI_AVAILABLE:
            raise RuntimeError("openai库未安装，无法执行LLM断言判断")
        
        load_dotenv()
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL")
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.semaphore = asyncio.Semaphore(semaphore_limit)
        
        if not self.api_key:
            raise RuntimeError("未设置OpenAI API密钥（通过--api-key参数或OPENAI_API_KEY环境变量）")
        
        self.client = AsyncOpenAI(base_url=self.base_url, api_key=self.api_key)
    
    async def judge_single_assertion(self, assertion: Dict[str, str], user_input: str, 
                                    agent_response: str, step_context: Dict[str, Any] = None) -> AssertionDetail:
        """判断单个断言（带并发控制）"""
        async with self.semaphore:
            system_prompt = """你是测试断言判断专家。你的任务是判断Agent的响应是否满足断言的预期要求。

判断标准：
1. 严格依据"预期结果"判断，不放宽标准
2. 如果响应包含预期内容或满足预期条件，视为通过
3. 如果响应缺少关键内容或明显不满足条件，视为失败
4. 置信度范围0-1，0.8以上表示高度确信

以JSON格式返回:
{
    "passed": true/false,
    "reasoning": "详细的判断理由，引用响应中的具体证据",
    "confidence": 0.95,
    "extracted_evidence": "从响应中提取的相关文本片段"
}"""

            # 构建判断提示
            prompt = f"""【断言判断任务】

断言ID: {assertion['id']}
验证内容: {assertion['content']}
预期结果: {assertion['expected']}

【用户输入】（前1500字符）:
```
{user_input[:1500]}
```

【Agent响应】（前2000字符）:
```
{agent_response[:2000]}
```

请仔细分析Agent响应是否满足预期要求，给出判断结果。"""

            start_time = asyncio.get_event_loop().time()
            
            try:
                resp = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0,
                    response_format={"type": "json_object"},
                    timeout=30
                )
                
                latency_ms = (asyncio.get_event_loop().time() - start_time) * 1000
                content = resp.choices[0].message.content
                result = json.loads(content)
                
                return AssertionDetail(
                    assertion_id=assertion['id'],
                    content=assertion['content'],
                    expected=assertion['expected'],
                    actual_response=agent_response,
                    status=AssertionStatus.PASSED if result.get('passed', False) else AssertionStatus.FAILED,
                    reasoning=result.get('reasoning', ''),
                    confidence=result.get('confidence', 0.0),
                    extracted_evidence=result.get('extracted_evidence', ''),
                    judgment_time=datetime.now().isoformat(),
                    model_used=self.model,
                    latency_ms=latency_ms
                )
                
            except Exception as e:
                latency_ms = (asyncio.get_event_loop().time() - start_time) * 1000
                return AssertionDetail(
                    assertion_id=assertion['id'],
                    content=assertion['content'],
                    expected=assertion['expected'],
                    actual_response=agent_response,
                    status=AssertionStatus.ERROR,
                    reasoning=f"判断过程出错: {str(e)}",
                    error_message=str(e),
                    judgment_time=datetime.now().isoformat(),
                    model_used=self.model,
                    latency_ms=latency_ms
                )


class OfflineAssertionRunner:
    """离线断言执行器主类"""
    
    def __init__(self, judge_engine: LLMJudgeEngine, cache: AssertionCache,
                 confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD):
        self.judge_engine = judge_engine
        self.cache = cache
        self.confidence_threshold = confidence_threshold
        self.stats = {
            'processed': 0,
            'cached': 0,
            'api_called': 0,
            'errors': 0
        }
    
    async def process_test_file(self, json_file: Path, incremental: bool = False,
                                only_failed_steps: bool = False) -> TestCaseJudgmentReport:
        """处理单个测试结果文件"""
        print(f"\n📂 处理文件: {json_file.name}")
        
        # 读取原始测试结果
        with open(json_file, 'r', encoding='utf-8') as f:
            test_data = json.load(f)
        
        case_id = test_data.get('case_id', 'unknown')
        case_name = test_data.get('case_name', 'Unknown')
        mode = test_data.get('mode', 'unknown')
        profile = test_data.get('profile')
        
        results = test_data.get('results', [])
        total_steps = len(results)
        
        print(f"   案例: {case_name} ({case_id})")
        print(f"   模式: {mode}" + (f" [Profile: {profile}]" if profile else ""))
        print(f"   总步骤: {total_steps}")
        
        step_judgments: List[StepJudgmentResult] = []
        tasks = []
        
        # 准备判断任务
        for step_result in results:
            step_status = step_result.get('status', '')
            
            # 如果指定了只处理失败步骤，跳过成功的
            if only_failed_steps and step_status == 'success':
                continue
            
            # 如果已经有LLM判断结果且是增量模式，检查是否需要重新判断
            if step_result.get('llm_judged') and incremental:
                existing_assertions = step_result.get('assertion_results', [])
                failed_existing = [a for a in existing_assertions if not a.get('passed')]
                if not failed_existing:
                    continue  # 已有判断且全部通过，跳过
            
            task = self._judge_step(step_result, case_id)
            tasks.append(task)
        
        # 并发执行所有判断任务（内部有信号量控制并发数）
        if tasks:
            print(f"   开始判断 {len(tasks)} 个步骤...")
            step_judgments = await asyncio.gather(*tasks)
        else:
            print("   没有需要判断的步骤（可能已全部缓存或通过）")
        
        # 计算统计信息
        total_assertions = sum(len(s.assertions) for s in step_judgments)
        passed = sum(1 for s in step_judgments for a in s.assertions if a.status == AssertionStatus.PASSED)
        failed = sum(1 for s in step_judgments for a in s.assertions if a.status == AssertionStatus.FAILED)
        errors = sum(1 for s in step_judgments for a in s.assertions if a.status == AssertionStatus.ERROR)
        unjudged = total_assertions - passed - failed - errors
        
        # 如果原始数据已有判断结果，合并统计
        for step_result in results:
            if step_result.get('llm_judged') and incremental:
                for existing in step_result.get('assertion_results', []):
                    if not existing.get('passed'):
                        total_assertions += 1
                        failed += 1
        
        pass_rate = passed / total_assertions if total_assertions > 0 else 0
        
        report = TestCaseJudgmentReport(
            case_id=case_id,
            case_name=case_name,
            mode=mode,
            profile=profile,
            original_file=str(json_file),
            judgment_time=datetime.now().isoformat(),
            model_used=self.judge_engine.model,
            total_steps=total_steps,
            judged_steps=len(step_judgments),
            total_assertions=total_assertions,
            passed_assertions=passed,
            failed_assertions=failed,
            error_assertions=errors,
            unjudged_assertions=unjudged,
            overall_pass_rate=pass_rate,
            step_results=step_judgments
        )
        
        # 打印统计
        print(f"\n✅ 判断完成:")
        print(f"   总断言: {total_assertions}")
        print(f"   通过: {passed} ✅")
        print(f"   失败: {failed} ❌")
        print(f"   错误: {errors} ⚠️")
        print(f"   缓存命中: {self.stats['cached']}")
        print(f"   API调用: {self.stats['api_called']}")
        print(f"   通过率: {pass_rate:.2%}")
        
        return report
    
    async def _judge_step(self, step_result: Dict, case_id: str) -> StepJudgmentResult:
        """判断单个步骤的所有断言"""
        step_id = step_result.get('step_id', 'unknown')
        step_title = step_result.get('step_title', '')
        session_key = step_result.get('session_key', '')
        session_title = step_result.get('session_title', '')
        user_input = step_result.get('user_input', '')
        agent_response = step_result.get('response', '')
        step_status = step_result.get('status', '')
        
        # 从原始测试数据中获取断言定义
        # 注意：原始JSON中的assertion_results可能只包含ID，需要从测试手册或原始数据恢复完整内容
        assertions_to_judge = self._extract_assertions_from_step(step_result)
        
        assertion_details: List[AssertionDetail] = []
        judgment_tasks = []
        
        for assertion in assertions_to_judge:
            # 检查缓存
            cached = self.cache.get(assertion, agent_response)
            if cached:
                self.stats['cached'] += 1
                assertion_details.append(cached)
            else:
                # 创建判断任务
                task = self._judge_with_cache(assertion, user_input, agent_response)
                judgment_tasks.append(task)
        
        # 执行需要API调用的判断
        if judgment_tasks:
            new_details = await asyncio.gather(*judgment_tasks)
            assertion_details.extend(new_details)
        
        # 计算步骤级别的统计
        passed_count = sum(1 for a in assertion_details if a.status == AssertionStatus.PASSED)
        total_count = len(assertion_details)
        step_pass_rate = passed_count / total_count if total_count > 0 else 0
        
        summary = {
            'total_assertions': total_count,
            'passed': passed_count,
            'failed': total_count - passed_count,
            'pass_rate': step_pass_rate,
            'avg_confidence': sum(a.confidence for a in assertion_details) / total_count if total_count > 0 else 0
        }
        
        return StepJudgmentResult(
            step_id=step_id,
            step_title=step_title,
            session_key=session_key,
            session_title=session_title,
            user_input=user_input,
            agent_response=agent_response,
            status=step_status,
            assertions=assertion_details,
            judgment_summary=summary
        )
    
    def _extract_assertions_from_step(self, step_result: Dict) -> List[Dict[str, str]]:
        """从步骤结果中提取断言定义"""
        assertions = []
        
        # 优先使用原始断言结果中的定义
        if 'assertion_results' in step_result and step_result['assertion_results']:
            for ar in step_result['assertion_results']:
                assertions.append({
                    'id': ar.get('assertion_id', 'unknown'),
                    'content': ar.get('content', ''),
                    'expected': ar.get('expected', '')
                })
        
        # 如果没有，尝试从步骤数据中提取（可能存储在其他字段）
        if not assertions and 'assertions' in step_result:
            for a in step_result['assertions']:
                assertions.append({
                    'id': a.get('id', 'unknown'),
                    'content': a.get('content', ''),
                    'expected': a.get('expected', '')
                })
        
        return assertions
    
    async def _judge_with_cache(self, assertion: Dict[str, str], user_input: str, 
                               agent_response: str) -> AssertionDetail:
        """带缓存的判断逻辑"""
        detail = await self.judge_engine.judge_single_assertion(assertion, user_input, agent_response)
        self.stats['api_called'] += 1
        
        # 写入缓存
        self.cache.set(assertion, agent_response, detail)
        
        return detail


class ReportGenerator:
    """报告生成器"""
    
    @staticmethod
    def generate_markdown_report(report: TestCaseJudgmentReport, output_path: Path):
        """生成 Markdown 格式报告"""
        md_content = f"""# 离线断言判断报告

## 测试信息

| 属性 | 值 |
|------|------|
| 案例ID | {report.case_id} |
| 案例名称 | {report.case_name} |
| 测试模式 | {report.mode} |
| OpenClaw Profile | {report.profile or 'default'} |
| 原始文件 | {report.original_file} |
| 判断时间 | {report.judgment_time} |
| 判断模型 | {report.model_used} |

## 统计摘要

| 指标 | 数值 |
|------|------|
| 总步骤数 | {report.total_steps} |
| 已判断步骤 | {report.judged_steps} |
| **总断言数** | **{report.total_assertions}** |
| ✅ 通过 | {report.passed_assertions} ({report.passed_assertions/report.total_assertions:.1%}) |
| ❌ 失败 | {report.failed_assertions} ({report.failed_assertions/report.total_assertions:.1%}) |
| ⚠️ 错误 | {report.error_assertions} |
| ❓ 未判断 | {report.unjudged_assertions} |
| **整体通过率** | **{report.overall_pass_rate:.2%}** |

## 详细判断结果

"""
        
        # 按Session分组
        sessions = {}
        for step in report.step_results:
            if step.session_key not in sessions:
                sessions[step.session_key] = []
            sessions[step.session_key].append(step)
        
        for session_key, steps in sessions.items():
            session_title = steps[0].session_title if steps else session_key
            md_content += f"### {session_key}: {session_title}\n\n"
            
            for step in steps:
                # 步骤标题和状态
                step_status_icon = "✅" if step.judgment_summary.get('pass_rate', 0) == 1.0 else "❌"
                md_content += f"#### {step_status_icon} Step {step.step_id}: {step.step_title}\n\n"
                
                # 步骤统计
                md_content += f"**步骤统计**: "
                md_content += f"断言 {step.judgment_summary.get('total_assertions', 0)} 个 | "
                md_content += f"通过 {step.judgment_summary.get('passed', 0)} | "
                md_content += f"失败 {step.judgment_summary.get('failed', 0)} | "
                md_content += f"平均置信度 {step.judgment_summary.get('avg_confidence', 0):.0%}\n\n"
                
                # 断言详情表格
                md_content += "| 断言ID | 结果 | 置信度 | 验证内容 | 判断理由 |\n"
                md_content += "|--------|------|--------|----------|----------|\n"
                
                for assertion in step.assertions:
                    icon = "✅" if assertion.status == AssertionStatus.PASSED else "❌" if assertion.status == AssertionStatus.FAILED else "⚠️"
                    conf_str = f"{assertion.confidence:.0%}" if assertion.confidence > 0 else "-"
                    content_short = assertion.content[:40] + "..." if len(assertion.content) > 40 else assertion.content
                    reason_short = assertion.reasoning[:50] + "..." if len(assertion.reasoning) > 50 else assertion.reasoning
                    
                    md_content += f"| {assertion.assertion_id} | {icon} | {conf_str} | {content_short} | {reason_short} |\n"
                
                md_content += "\n"
                
                # 失败的断言详情（可折叠）
                failed_assertions = [a for a in step.assertions if a.status == AssertionStatus.FAILED]
                if failed_assertions:
                    md_content += "<details>\n<summary>❌ 查看失败断言详情</summary>\n\n"
                    for fa in failed_assertions:
                        md_content += f"**{fa.assertion_id}**: {fa.content}\n\n"
                        md_content += f"- **预期**: {fa.expected}\n"
                        md_content += f"- **实际响应片段**: `{fa.extracted_evidence[:200]}`\n"
                        md_content += f"- **判断理由**: {fa.reasoning}\n"
                        md_content += f"- **置信度**: {fa.confidence:.2%}\n\n"
                    md_content += "</details>\n\n"
        
        # 写入文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        print(f"📝 Markdown报告已生成: {output_path}")
    
    @staticmethod
    def generate_json_report(report: TestCaseJudgmentReport, output_path: Path):
        """生成 JSON 格式报告"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report.to_dict(), f, ensure_ascii=False, indent=2)
        print(f"📊 JSON报告已生成: {output_path}")
    
    @staticmethod
    def generate_csv_summary(report: TestCaseJudgmentReport, output_path: Path):
        """生成 CSV 摘要（便于Excel分析）"""
        import csv
        
        rows = []
        for step in report.step_results:
            for assertion in step.assertions:
                rows.append({
                    'case_id': report.case_id,
                    'case_name': report.case_name,
                    'mode': report.mode,
                    'profile': report.profile or '',
                    'session_key': step.session_key,
                    'step_id': step.step_id,
                    'step_title': step.step_title,
                    'assertion_id': assertion.assertion_id,
                    'assertion_content': assertion.content,
                    'expected': assertion.expected,
                    'status': assertion.status.value,
                    'confidence': assertion.confidence,
                    'reasoning': assertion.reasoning,
                    'model_used': assertion.model_used,
                    'judgment_time': assertion.judgment_time
                })
        
        if rows:
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            print(f"📈 CSV摘要已生成: {output_path}")


async def main():
    parser = argparse.ArgumentParser(
        description='OpenClaw 离线断言判断工具 - 对测试收集的Agent回复进行批量LLM断言判断'
    )
    
    # 输入输出参数
    parser.add_argument('--input', '-i', type=str, required=True,
                        help='输入的测试结果JSON文件路径，支持通配符（如: results/*.json）')
    parser.add_argument('--output', '-o', type=str, default='./assertion_reports',
                        help='输出报告目录（默认: ./assertion_reports）')
    parser.add_argument('--format', '-f', type=str, choices=['markdown', 'json', 'csv', 'all'],
                        default='all', help='输出格式（默认: all）')
    
    # LLM判断参数
    parser.add_argument('--model', '-m', type=str, default=DEFAULT_MODEL,
                        help=f'用于断言判断的LLM模型（默认: {DEFAULT_MODEL}）')
    parser.add_argument('--api-key', type=str, default=None,
                        help='OpenAI API密钥（或设置OPENAI_API_KEY环境变量）')
    parser.add_argument('--base-url', type=str, default=None,
                        help='LLM API基础URL（或设置OPENAI_BASE_URL环境变量）')
    parser.add_argument('--confidence-threshold', '-t', type=float, default=DEFAULT_CONFIDENCE_THRESHOLD,
                        help=f'置信度阈值，低于此值的判断视为不确定（默认: {DEFAULT_CONFIDENCE_THRESHOLD}）')
    parser.add_argument('--max-concurrent', '-c', type=int, default=MAX_CONCURRENT_JUDGMENTS,
                        help=f'最大并发判断数（默认: {MAX_CONCURRENT_JUDGMENTS}）')
    
    # 处理模式参数
    parser.add_argument('--incremental', action='store_true',
                        help='增量模式：只判断之前失败的断言或新步骤')
    parser.add_argument('--only-failed-steps', action='store_true',
                        help='只处理测试执行时失败的步骤')
    parser.add_argument('--skip-cached', action='store_true',
                        help='跳过已缓存的判断结果（强制重新判断）')
    
    # 对比模式
    parser.add_argument('--compare', type=str, nargs=2, metavar=('FILE1', 'FILE2'),
                        help='对比两个测试结果文件的断言通过情况')
    
    args = parser.parse_args()
    
    # 检查依赖
    if not OPENAI_AVAILABLE:
        print("❌ 错误: 未安装openai库")
        print("   安装命令: pip install openai")
        sys.exit(1)
    
    # 创建输出目录
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 初始化组件
    cache = AssertionCache()
    judge_engine = LLMJudgeEngine(
        base_url=args.base_url,
        api_key=args.api_key,
        model=args.model,
        semaphore_limit=args.max_concurrent
    )
    
    runner = OfflineAssertionRunner(
        judge_engine=judge_engine,
        cache=cache,
        confidence_threshold=args.confidence_threshold
    )
    
    # 处理对比模式
    if args.compare:
        print("🔍 对比模式")
        # TODO: 实现对比逻辑
        return
    
    # 解析输入文件（支持通配符）
    input_pattern = args.input
    json_files = glob.glob(input_pattern)
    
    if not json_files:
        print(f"❌ 未找到匹配的文件: {input_pattern}")
        sys.exit(1)
    
    print(f"📂 找到 {len(json_files)} 个测试结果文件")
    
    # 处理每个文件
    for json_file in json_files:
        json_path = Path(json_file)
        if not json_path.exists():
            print(f"⚠️  跳过不存在的文件: {json_file}")
            continue
        
        try:
            # 执行离线断言判断
            report = await runner.process_test_file(
                json_path,
                incremental=args.incremental,
                only_failed_steps=args.only_failed_steps
            )
            
            # 生成报告
            base_name = json_path.stem
            if args.format in ['markdown', 'all']:
                md_path = output_dir / f"{base_name}_assertion_report.md"
                ReportGenerator.generate_markdown_report(report, md_path)
            
            if args.format in ['json', 'all']:
                json_report_path = output_dir / f"{base_name}_assertion_report.json"
                ReportGenerator.generate_json_report(report, json_report_path)
            
            if args.format in ['csv', 'all']:
                csv_path = output_dir / f"{base_name}_assertions.csv"
                ReportGenerator.generate_csv_summary(report, csv_path)
            
            # 生成回写文件（更新原始JSON的判断结果）
            updated_json_path = output_dir / f"{base_name}_with_judgments.json"
            await runner._update_original_json(json_path, report, updated_json_path)
            
        except Exception as e:
            print(f"❌ 处理文件 {json_file} 时出错: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    print(f"\n✅ 所有文件处理完成！报告保存在: {output_dir.absolute()}")


if __name__ == "__main__":
    asyncio.run(main())
