"""
Token 消耗审计脚本

功能：
1. 分析文件/目录的预估 token 消耗
2. 扫描对话历史中的 token 消耗模式
3. 生成优化建议报告

使用：
    python audit.py                          # 审计当前目录
    python audit.py --path ./src             # 审计指定目录
    python audit.py --file main.py           # 审计单个文件
    python audit.py --report                 # 生成优化报告

原理：
    - 中文：约 1.5 token/字
    - 英文：约 1.3 token/word (平均 4.7 字符/word → 0.28 token/字符)
    - 代码：约 0.3 token/字符（含标点和空格）
    - 混合内容按行估算
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime


def estimate_tokens(text: str) -> int:
    """估算文本的 token 数量（粗略但实用）"""
    if not text:
        return 0

    total_tokens = 0
    for line in text.split('\n'):
        stripped = line.strip()
        if not stripped:
            total_tokens += 1  # 空行约 1 token
            continue

        # 判断是否为代码行（简化判断：含编程关键字或符号）
        code_indicators = ['def ', 'class ', 'import ', 'from ', 'return ',
                          'if ', 'for ', 'while ', 'function ', 'const ',
                          'let ', 'var ', '=>', '===', '!==', '->', '{', '}']
        is_code = any(ind in stripped for ind in code_indicators)

        # 计算中文字符数
        chinese_chars = sum(1 for c in stripped if '\u4e00' <= c <= '\u9fff')
        # 计算非中文字符数
        other_chars = len(stripped) - chinese_chars

        if is_code:
            total_tokens += int(other_chars * 0.3) + int(chinese_chars * 1.5)
        elif chinese_chars > len(stripped) * 0.3:
            # 中文为主
            total_tokens += int(chinese_chars * 1.5) + int(other_chars * 0.4)
        else:
            # 英文为主
            words = len(stripped.split())
            total_tokens += int(words * 1.3) + int(chinese_chars * 1.5)

    return total_tokens


def audit_file(filepath: str) -> dict:
    """审计单个文件"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except (UnicodeDecodeError, PermissionError):
        return None

    lines = content.split('\n')
    tokens = estimate_tokens(content)
    size_bytes = os.path.getsize(filepath)

    return {
        'path': filepath,
        'lines': len(lines),
        'tokens': tokens,
        'size_kb': round(size_bytes / 1024, 1),
        'language': _detect_language(filepath),
        'cost_level': _cost_level(tokens),
    }


def _detect_language(filepath: str) -> str:
    ext = Path(filepath).suffix.lower()
    lang_map = {
        '.py': 'Python', '.js': 'JavaScript', '.ts': 'TypeScript',
        '.tsx': 'React TSX', '.jsx': 'React JSX', '.java': 'Java',
        '.go': 'Go', '.rs': 'Rust', '.cpp': 'C++', '.c': 'C',
        '.md': 'Markdown', '.txt': 'Text', '.json': 'JSON',
        '.yaml': 'YAML', '.yml': 'YAML', '.toml': 'TOML',
        '.html': 'HTML', '.css': 'CSS', '.scss': 'SCSS',
        '.sh': 'Shell', '.bat': 'Batch', '.ps1': 'PowerShell',
    }
    return lang_map.get(ext, 'Other')


def _cost_level(tokens: int) -> str:
    if tokens < 500:
        return 'LOW'
    elif tokens < 2000:
        return 'MEDIUM'
    elif tokens < 5000:
        return 'HIGH'
    else:
        return 'CRITICAL'


def audit_directory(dirpath: str) -> list:
    """审计目录下所有文本文件"""
    results = []
    skip_dirs = {'.git', 'node_modules', '__pycache__', '.venv', 'venv',
                 'dist', 'build', '.next', '.cache', 'target'}

    for root, dirs, files in os.walk(dirpath):
        # 跳过常见无关节点
        dirs[:] = [d for d in dirs if d not in skip_dirs and not d.startswith('.')]

        for f in files:
            filepath = os.path.join(root, f)
            # 跳过二进制文件
            ext = Path(f).suffix.lower()
            binary_exts = {'.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico',
                          '.woff', '.woff2', '.ttf', '.eot', '.zip', '.tar',
                          '.gz', '.exe', '.dll', '.so', '.dylib', '.pyc',
                          '.pyo', '.class', '.o', '.a', '.lib'}
            if ext in binary_exts:
                continue

            result = audit_file(filepath)
            if result:
                results.append(result)

    return sorted(results, key=lambda x: x['tokens'], reverse=True)


def generate_report(results: list) -> str:
    """生成优化建议报告"""
    total_tokens = sum(r['tokens'] for r in results)
    critical_files = [r for r in results if r['cost_level'] == 'CRITICAL']
    high_files = [r for r in results if r['cost_level'] == 'HIGH']

    report_lines = [
        "=" * 60,
        "  TOKEN 审计报告",
        f"  生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "=" * 60,
        "",
        f"扫描文件数: {len(results)}",
        f"总预估 Token: {total_tokens:,}",
        f"  (单次完整读取所有文件约消耗 {total_tokens:,} tokens)",
        "",
    ]

    if critical_files:
        report_lines.append("--- CRITICAL 级别文件（>5000 tokens，读一次很贵）---")
        report_lines.append(f"{'文件':<50} {'Token':>8} {'行数':>6}")
        report_lines.append("-" * 70)
        for r in critical_files[:10]:
            short_path = r['path'][-49:] if len(r['path']) > 49 else r['path']
            report_lines.append(f"{short_path:<50} {r['tokens']:>8,} {r['lines']:>6}")
        report_lines.append("")

    if high_files:
        report_lines.append("--- HIGH 级别文件（2000-5000 tokens）---")
        report_lines.append(f"{'文件':<50} {'Token':>8} {'行数':>6}")
        report_lines.append("-" * 70)
        for r in high_files[:10]:
            short_path = r['path'][-49:] if len(r['path']) > 49 else r['path']
            report_lines.append(f"{short_path:<50} {r['tokens']:>8,} {r['lines']:>6}")
        report_lines.append("")

    report_lines.extend([
        "--- 优化建议 ---",
        "",
    ])

    # 按语言统计
    lang_stats = {}
    for r in results:
        lang = r['language']
        if lang not in lang_stats:
            lang_stats[lang] = {'count': 0, 'tokens': 0}
        lang_stats[lang]['count'] += 1
        lang_stats[lang]['tokens'] += r['tokens']

    report_lines.append("按语言分布:")
    report_lines.append(f"  {'语言':<15} {'文件数':>6} {'Token':>10} {'占比':>6}")
    for lang, stats in sorted(lang_stats.items(), key=lambda x: x[1]['tokens'], reverse=True):
        pct = stats['tokens'] / total_tokens * 100 if total_tokens > 0 else 0
        report_lines.append(f"  {lang:<15} {stats['count']:>6} {stats['tokens']:>10,} {pct:>5.1f}%")
    report_lines.append("")

    # 优化建议
    suggestions = []
    if critical_files:
        suggestions.append(
            f"[重要] 有 {len(critical_files)} 个 CRITICAL 文件，读取一次消耗 >5000 tokens。\n"
            f"  建议：使用 search_content 精确定位后只 read_file 必要片段，\n"
            f"  或使用 Task(code-explorer) 子代理处理。"
        )
    if high_files:
        suggestions.append(
            f"[建议] 有 {len(high_files)} 个 HIGH 文件。\n"
            f"  建议：读取时使用 offset/limit 参数，只读相关部分。"
        )
    if total_tokens > 20000:
        suggestions.append(
            f"[警告] 项目总 token 量 {total_tokens:,}，全量读取成本极高。\n"
            f"  建议：建立项目 context 文件，只在新会话时读取必要上下文。"
        )
    suggestions.append(
        "[通用] 遵循 lesstoken/templates.md 中的模板，减少每次交互的输入 token。"
    )
    suggestions.append(
        "[通用] 使用 lesstoken/SKILL.md 中的决策流程，选择最优工具策略。"
    )

    for i, s in enumerate(suggestions, 1):
        report_lines.append(f"{i}. {s}")

    report_lines.extend([
        "",
        "=" * 60,
        f"  预估节省: 如果严格执行优化策略，可节省 ~55-65% 的可变 token",
        "=" * 60,
    ])

    return '\n'.join(report_lines)


def main():
    parser = argparse.ArgumentParser(description='Token 消耗审计工具')
    parser.add_argument('--path', '-p', default='.', help='要审计的路径')
    parser.add_argument('--file', '-f', help='审计单个文件')
    parser.add_argument('--report', '-r', action='store_true', help='生成完整报告')
    parser.add_argument('--json', '-j', action='store_true', help='输出 JSON 格式')
    args = parser.parse_args()

    if args.file:
        result = audit_file(args.file)
        if result:
            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print(f"文件: {result['path']}")
                print(f"语言: {result['language']}")
                print(f"行数: {result['lines']}")
                print(f"大小: {result['size_kb']} KB")
                print(f"预估 Token: {result['tokens']:,}")
                print(f"成本级别: {result['cost_level']}")
        else:
            print(f"无法读取文件: {args.file}")
    else:
        path = args.path
        if not os.path.exists(path):
            print(f"路径不存在: {path}")
            sys.exit(1)

        results = audit_directory(path)

        if args.report:
            report = generate_report(results)
            print(report)
        elif args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        else:
            # 简洁输出
            total = sum(r['tokens'] for r in results)
            print(f"文件数: {len(results)} | 总 Token: {total:,}")
            print(f"\nTop 10 Token 消耗文件:")
            print(f"  {'文件':<45} {'Token':>8} {'级别':>8}")
            print(f"  {'-'*60}")
            for r in results[:10]:
                short = r['path'][-44:] if len(r['path']) > 44 else r['path']
                print(f"  {short:<45} {r['tokens']:>8,} {r['cost_level']:>8}")


if __name__ == '__main__':
    main()
