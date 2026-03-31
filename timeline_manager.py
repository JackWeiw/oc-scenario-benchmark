
#!/usr/bin/env python3
"""
时间线管理模块 - 动态替换测试手册中的日期
解决测试执行时时间线错乱问题

用法:
    # 预览时间线替换
    python3 timeline_manager.py --preview --case 001 --base-date 2026-03-20
    
    # 生成替换后的测试手册
    python3 timeline_manager.py --generate --case 001 --base-date 2026-03-20 --output temp/
"""

import os
import re
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path


class TimelineManager:
    """时间线管理器"""
    
    def __init__(self, base_date=None, test_cases_dir=None):
        """
        Args:
            base_date: 基准日期 (YYYY-MM-DD)，默认为今天
            test_cases_dir: 测试用例目录路径
        """
        # 设置基准日期
        if base_date:
            self.base_date = datetime.strptime(base_date, "%Y-%m-%d")
        else:
            self.base_date = datetime.now()
        
        # 设置测试用例目录
        if test_cases_dir:
            self.test_cases_dir = Path(test_cases_dir)
        else:
            self.test_cases_dir = Path(__file__).resolve().parent / "test_cases"
        
        print("🕰️  时间线管理器初始化")
        print("   基准日期: {} ({})".format(
            self.base_date.strftime('%Y-%m-%d'),
            self._get_weekday_cn(self.base_date)
        ))
        print("   测试用例目录: {}".format(self.test_cases_dir))
        
        # 测试用例时间线配置
        self.case_timelines = {
            "001": {
                "name": "AI内容策展",
                "days": 5,
                "day_labels": ["周一", "周二", "周三", "周四", "周五"],
                "reference_start_date": "2026-03-01"
            },
            "002": {
                "name": "创意内容工坊",
                "days": 5,
                "day_labels": ["周一", "周二", "周三", "周四", "周五"],
                "reference_start_date": "2026-03-01"
            },
            "003": {
                "name": "个人Agent助理",
                "days": 5,
                "day_labels": ["周一", "周二", "周三", "周四", "周五"],
                "reference_start_date": "2026-03-01"
            },
            "004": {
                "name": "量化交易执行",
                "days": 9,
                "day_labels": ["Day1", "Day2", "Day3", "Day4", "Day5", "Day6", "Day7", "Day8", "Day9"],
                "reference_start_date": "2026-03-02"
            },
            "005": {
                "name": "研究与学习",
                "days": 5,
                "day_labels": ["周一", "周二", "周三", "周四", "周五"],
                "reference_start_date": "2026-03-01"
            }
        }
    
    def _get_weekday_cn(self, date):
        """获取中文星期几"""
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        return weekdays[date.weekday()]
    
    def _get_weekday_en(self, date):
        """获取英文星期几"""
        weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        return weekdays[date.weekday()]
    
    def load_case_timeline(self, case_id):
        """加载测试用例的时间线配置"""
        return self.case_timelines.get(case_id, {
            "name": "CASE_{}".format(case_id),
            "days": 5,
            "day_labels": ["Day1", "Day2", "Day3", "Day4", "Day5"],
            "reference_start_date": "2026-01-01"
        })
    
    def get_date_mapping(self, case_id):
        """
        获取日期映射表
        
        Returns:
            {
                "2026-03-01": "2026-03-20",
                "2026-03-02": "2026-03-21",
                "3月1日": "3月20日",
                "周一": "周五"
            }
        """
        timeline = self.load_case_timeline(case_id)
        reference_start = datetime.strptime(timeline["reference_start_date"], "%Y-%m-%d")
        
        mapping = {}
        
        # 生成日期映射
        for day_offset in range(timeline["days"]):
            ref_date = reference_start + timedelta(days=day_offset)
            target_date = self.base_date + timedelta(days=day_offset)
            
            # YYYY-MM-DD 格式
            ref_date_str = ref_date.strftime("%Y-%m-%d")
            target_date_str = target_date.strftime("%Y-%m-%d")
            mapping[ref_date_str] = target_date_str
            
            # 月日格式 (中文)
            ref_md_cn = "{}月{}日".format(ref_date.month, ref_date.day)
            target_md_cn = "{}月{}日".format(target_date.month, target_date.day)
            mapping[ref_md_cn] = target_md_cn
            
            # 月日格式 (英文)
            ref_md_en = ref_date.strftime("%B %d")
            target_md_en = target_date.strftime("%B %d")
            mapping[ref_md_en] = target_md_en
            
            # 星期几 (中文)
            if day_offset < len(timeline["day_labels"]):
                ref_weekday = timeline["day_labels"][day_offset]
                target_weekday = self._get_weekday_cn(target_date)
                if ref_weekday != target_weekday:
                    mapping[ref_weekday] = target_weekday
            
            # 星期几 (英文)
            ref_weekday_en = self._get_weekday_en(ref_date)
            target_weekday_en = self._get_weekday_en(target_date)
            if ref_weekday_en != target_weekday_en:
                mapping[ref_weekday_en] = target_weekday_en
        
        # 特殊相对日期
        mapping["今天"] = "今天"
        mapping["昨天"] = "昨天"
        mapping["明天"] = "明天"
        
        return mapping
    
    def replace_dates_in_content(self, content, case_id):
        """
        替换内容中的日期
        
        Returns:
            (替换后的内容, 替换列表)
        """
        mapping = self.get_date_mapping(case_id)
        replacements = []
        
        # 按长度降序排序，避免部分匹配
        sorted_keys = sorted(mapping.keys(), key=len, reverse=True)
        
        result = content
        for old_str in sorted_keys:
            new_str = mapping[old_str]
            if old_str in result and old_str != new_str:
                # 使用正则确保全词匹配
                pattern = re.escape(old_str)
                # 检查是否为单词边界或日期模式
                if re.search(r'\b' + pattern + r'\b', result):
                    result = re.sub(r'\b' + pattern + r'\b', new_str, result)
                    replacements.append((old_str, new_str))
                else:
                    # 对于没有单词边界的情况（如中文）
                    result = result.replace(old_str, new_str)
                    replacements.append((old_str, new_str))
        
        return result, replacements
    
    def load_test_manual(self, case_id, test_mode="online"):
        """加载测试手册内容
        
        Args:
            case_id: 测试用例ID
            test_mode: "online" 或 "offline"
        """
        if test_mode == "offline":
            manual_file = self.test_cases_dir / "offline" / "CASE_{}_offline.md".format(case_id)
        else:
            manual_file = self.test_cases_dir / "online" / "CASE_{}.md".format(case_id)
        
        if not manual_file.exists():
            print("⚠️  警告: 测试手册不存在: {}".format(manual_file))
            return None
        
        with open(manual_file, 'r', encoding='utf-8') as f:
            return f.read()
    
    def preview_case(self, case_id, test_mode="online"):
        """预览测试用例的时间线替换
        
        Args:
            case_id: 测试用例ID
            test_mode: "online" 或 "offline"
        """
        print("\n" + "="*60)
        print("📋 CASE_{} 时间线替换预览 [{}模式]".format(case_id, test_mode))
        print("="*60)
        
        timeline = self.load_case_timeline(case_id)
        print("\n测试用例: {}".format(timeline['name']))
        print("持续天数: {}天".format(timeline['days']))
        print("基准日期: {}".format(self.base_date.strftime('%Y-%m-%d')))
        print("测试手册模式: {}".format(test_mode))
        
        # 显示日期映射
        print("\n📅 日期映射表:")
        mapping = self.get_date_mapping(case_id)
        
        # 分组显示
        print("\n  【YYYY-MM-DD格式】:")
        for old, new in sorted(mapping.items()):
            if re.match(r'\d{4}-\d{2}-\d{2}', old) and old != new:
                print("    {} → {}".format(old, new))
        
        print("\n  【月日格式】:")
        for old, new in sorted(mapping.items()):
            if '月' in old and old != new:
                print("    {} → {}".format(old, new))
        
        print("\n  【星期几】:")
        for old, new in sorted(mapping.items()):
            if '周' in old and old != new:
                print("    {} → {}".format(old, new))
        
        # 预览内容替换
        content = self.load_test_manual(case_id, test_mode)
        if content:
            _, replacements = self.replace_dates_in_content(content, case_id)
            print("\n🔄 内容替换统计: {}处".format(len(replacements)))
            if replacements:
                print("\n  前10个替换:")
                for i, (old, new) in enumerate(replacements[:10]):
                    print("    {}. {} → {}".format(i+1, old, new))
                if len(replacements) > 10:
                    print("    ... 还有 {} 个替换".format(len(replacements) - 10))
    
    def generate_processed_manual(self, case_id, output_dir, test_mode="online"):
        """生成处理后的测试手册
        
        Args:
            case_id: 测试用例ID
            output_dir: 输出目录
            test_mode: "online" 或 "offline"
        """
        content = self.load_test_manual(case_id, test_mode)
        if not content:
            return None
        
        processed_content, replacements = self.replace_dates_in_content(content, case_id)
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        mode_suffix = "_offline" if test_mode == "offline" else ""
        output_file = output_path / "CASE_{}{}_测试执行手册_处理版.md".format(case_id, mode_suffix)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            # 添加时间线处理说明头部
            f.write("<!-- 时间线处理信息 -->\n")
            f.write("<!-- 基准日期: {} -->\n".format(self.base_date.strftime('%Y-%m-%d')))
            f.write("<!-- 替换数量: {} -->\n\n".format(len(replacements)))
            f.write(processed_content)
        
        print("✅ 处理完成: {}".format(output_file))
        print("   替换数量: {}".format(len(replacements)))
        return output_file


def main():
    parser = argparse.ArgumentParser(description='时间线管理工具')
    parser.add_argument('--case', type=str, help='测试用例ID (001-006)')
    parser.add_argument('--base-date', type=str, help='基准日期 (YYYY-MM-DD)，默认今天')
    parser.add_argument('--test-cases-dir', type=str, help='测试用例目录路径')
    parser.add_argument('--test-mode', type=str, choices=['online', 'offline'],
                        default='online', help='测试手册模式 (online/offline)，默认 online')
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--preview', action='store_true', help='预览时间线替换')
    group.add_argument('--preview-all', action='store_true', help='预览所有测试用例')
    group.add_argument('--generate', action='store_true', help='生成处理后的测试手册')
    
    parser.add_argument('--output', type=str, default='./temp', help='输出目录 (仅用于--generate)')
    
    args = parser.parse_args()
    
    # 创建管理器
    tm = TimelineManager(
        base_date=args.base_date,
        test_cases_dir=args.test_cases_dir
    )
    
    if args.preview_all:
        # 预览所有测试用例
        for case_id in ["001", "002", "003", "004", "005"]:
            tm.preview_case(case_id, args.test_mode)
    elif args.preview:
        # 预览单个测试用例
        if not args.case:
            print("❌ 错误: --preview 需要 --case 参数")
            return
        tm.preview_case(args.case, args.test_mode)
    elif args.generate:
        # 生成处理后的测试手册
        if not args.case:
            print("❌ 错误: --generate 需要 --case 参数")
            return
        tm.generate_processed_manual(args.case, args.output, args.test_mode)


if __name__ == "__main__":
    main()

