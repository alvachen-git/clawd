#!/usr/bin/env python3
"""PDF → Markdown/JSON 便捷工具 (基于 OpenDataLoader PDF)
用法:
    pdf2md.py input.pdf                    # 输出到 input_md/
    pdf2md.py input.pdf -o output_dir/      # 指定输出目录
    pdf2md.py input.pdf -f md              # 只输出 markdown
    pdf2md.py input.pdf -f json            # 只输出 json
    pdf2md.py file1.pdf file2.pdf          # 批量转换
    pdf2md.py -r folder/                   # 递归扫描所有 PDF
    pdf2md.py input.pdf --verbose          # 显示详细输出
"""

import sys
import os
import argparse
import glob

# 添加 venv 路径
VENV_PYTHON = "/Users/alvachen/clawd/.venv-odl/bin/python3"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def get_python():
    """获取正确的 Python 解释器"""
    return VENV_PYTHON


def find_pdfs(path, recursive=False):
    """递归或非递归查找 PDF 文件"""
    if os.path.isfile(path):
        return [path]
    
    if recursive:
        # 递归搜索所有子目录
        pattern = os.path.join(path, "**", "*.pdf")
        return glob.glob(pattern, recursive=True)
    else:
        # 只搜索当前目录
        return [os.path.join(path, f) for f in os.listdir(path) 
                if f.lower().endswith('.pdf')]


def run_convert(input_list, output_dir, format_str, verbose=False):
    """通过 venv Python 执行转换"""
    import subprocess
    
    venv_python = get_python()
    
    # 设置 Java 环境
    env = os.environ.copy()
    env['JAVA_HOME'] = "/opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home"
    env['PATH'] = f"{env['JAVA_HOME']}/bin:{env['PATH']}"
    
    code = f"""
import opendataloader_pdf
opendataloader_pdf.convert(
    input_path={input_list},
    output_dir='{output_dir}',
    format='{format_str}'
)
"""
    result = subprocess.run(
        [venv_python, '-c', code],
        env=env,
        capture_output=True,
        text=True
    )
    
    if verbose or result.stdout:
        if result.stdout:
            print(result.stdout)
    
    if result.stderr:
        # 只打印关键信息，忽略常见警告
        for line in result.stderr.split('\n'):
            if line.strip() and '警告' not in line and 'WARNING' not in line and 'Info' not in line:
                if verbose:
                    print(f"[DEBUG] {line}", file=sys.stderr)
                else:
                    print(line, file=sys.stderr)
    
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(
        description='PDF → Markdown/JSON 转换工具',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('inputs', nargs='*', default=[], help='输入 PDF 文件或目录')
    parser.add_argument('-o', '--output', default=None, help='输出目录（默认: 输入文件同名_md）')
    parser.add_argument('-f', '--format', default='markdown,json', 
                        help='输出格式（默认: markdown,json）')
    parser.add_argument('-r', '--recursive', action='store_true',
                        help='递归扫描子目录中的 PDF')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='显示详细调试信息')
    
    args = parser.parse_args()
    
    # 如果没有输入，显示帮助
    if not args.inputs:
        parser.print_help()
        print("\n💡 示例:")
        print("   pdf2md.py input.pdf")
        print("   pdf2md.py -r ./papers/")
        print("   pdf2md.py *.pdf -o results/")
        return 0
    
    # 构建输入路径列表
    inputs = []
    for inp in args.inputs:
        if os.path.isdir(inp):
            pdfs = find_pdfs(inp, args.recursive)
            inputs.extend(pdfs)
            if args.verbose:
                print(f"[DEBUG] 在 {inp} 中找到 {len(pdfs)} 个 PDF")
        elif os.path.isfile(inp):
            inputs.append(inp)
        else:
            # 尝试作为 glob pattern
            matched = glob.glob(inp)
            inputs.extend(matched)
    
    # 去重
    inputs = list(dict.fromkeys(inputs))
    
    if not inputs:
        print("❌ 没有找到 PDF 文件")
        return 1
    
    # 确定输出目录
    if args.output:
        output_dir = args.output
    elif len(inputs) == 1:
        base = os.path.splitext(os.path.basename(inputs[0]))[0]
        output_dir = f"{base}_md"
    else:
        output_dir = "pdf_output"
    
    os.makedirs(output_dir, exist_ok=True)
    
    # 转换
    print(f"📄 转换 {len(inputs)} 个文件...")
    print(f"📁 输出目录: {output_dir}")
    print(f"📝 格式: {args.format}")
    if args.recursive:
        print("🔁 递归模式: 开启")
    print()
    
    # 逐个转换并显示进度
    success_count = 0
    fail_count = 0
    
    for i, pdf_path in enumerate(inputs, 1):
        basename = os.path.basename(pdf_path)
        print(f"[{i}/{len(inputs)}] 处理: {basename}")
        
        # 为每个文件创建独立输出目录（避免重名覆盖）
        file_base = os.path.splitext(basename)[0]
        file_output = os.path.join(output_dir, file_base)
        os.makedirs(file_output, exist_ok=True)
        
        if run_convert([pdf_path], file_output, args.format, args.verbose):
            success_count += 1
            # 显示输出
            for f in os.listdir(file_output):
                size = os.path.getsize(os.path.join(file_output, f))
                print(f"   ✅ {f} ({size:,} bytes)")
        else:
            fail_count += 1
            print(f"   ❌ 失败")
        print()
    
    # 总结
    print("=" * 40)
    if fail_count == 0:
        print(f"✅ 全部完成! ({success_count}/{len(inputs)})")
    else:
        print(f"⚠️  完成 (成功: {success_count}, 失败: {fail_count})")
    
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
