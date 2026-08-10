#!/usr/bin/env python3
"""
extract_functions.py — 从 .c 文件中提取函数签名、参数和函数体。

用法:
    python extract_functions.py <source_dir> [--output functions.json]

输出 JSON 格式:
[
  {
    "file": "Source/Damping_cD_JCmp.c",
    "functions": [
      {
        "name": "JCmp",
        "signature": "void JCmp(void)",
        "params": [],
        "return_type": "void",
        "body": "...",
        "line_start": 217,
        "line_end": 310
      }
    ]
  }
]
"""

import json
import os
import re
import sys
from pathlib import Path


def find_c_files(source_dir: str) -> list[str]:
    """递归查找目录下所有 .c 文件。"""
    result = []
    for root, _, files in os.walk(source_dir):
        for f in files:
            if f.endswith(".c"):
                result.append(os.path.join(root, f))
    result.sort()
    return result


def extract_functions(filepath: str) -> list[dict]:
    """从单个 .c 文件中提取所有函数定义。"""
    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    content = "".join(lines)
    functions = []

    # 匹配函数定义，支持两种风格：
    # 1. 标准 C: void JCmp(void) {
    # 2. AUTOSAR: FUNC(void, DampingSwc_CODE) Damping_calculateDemand(void) {
    func_patterns = [
        # AUTOSAR FUNC 宏风格
        re.compile(
            r"^FUNC\s*\([^)]*\)\s+"
            r"([a-zA-Z_][a-zA-Z0-9_]*)"
            r"\s*\(([^)]*)\)\s*\{?",
            re.MULTILINE,
        ),
        # 标准 C 风格
        re.compile(
            r"^((?:static\s+)?(?:const\s+)?(?:unsigned\s+)?(?:signed\s+)?"
            r"(?:void|int|float|float32|float64|uint8|uint16|uint32|sint8|sint16|sint32|boolean|Nm|tVehicleSpeed|tAssistTorque)"
            r"(?:\s*\*?\s+))"
            r"([a-zA-Z_][a-zA-Z0-9_]*)"
            r"\s*\(([^)]*)\)\s*\{?",
            re.MULTILINE,
        ),
    ]

    for pattern in func_patterns:
        for match in pattern.finditer(content):
            groups = match.groups()
            # AUTOSAR 风格: group(1)=func_name, group(2)=params
            # 标准 C 风格: group(1)=return_type, group(2)=func_name, group(3)=params
            if len(groups) == 2:
                return_type = "void"  # AUTOSAR FUNC macro
                func_name = groups[0].strip()
                params_str = groups[1].strip()
            else:
                return_type = groups[0].strip()
                func_name = groups[1].strip()
                params_str = groups[2].strip()

            # 跳过已经提取过的函数（避免重复）
            if any(f["name"] == func_name for f in functions):
                continue

            # 跳过前向声明（没有函数体的）
            after_match = content[match.end() :].lstrip()
            if not after_match or after_match[0] == ";":
                continue

            # 解析参数
            params = []
            if params_str and params_str != "void":
                for p in params_str.split(","):
                    p = p.strip()
                    if p:
                        params.append(p)

            # 找到函数体（匹配大括号）
            line_start = content[: match.start()].count("\n") + 1
            body_start = content.find("{", match.start())
            if body_start == -1:
                continue

            # 计算匹配的闭合大括号
            brace_count = 0
            body_end = body_start
            for i in range(body_start, len(content)):
                if content[i] == "{":
                    brace_count += 1
                elif content[i] == "}":
                    brace_count -= 1
                    if brace_count == 0:
                        body_end = i + 1
                        break

            body = content[body_start:body_end]
            line_end = content[:body_end].count("\n") + 1

            functions.append(
                {
                    "name": func_name,
                    "signature": f"{return_type} {func_name}({params_str})",
                    "params": params,
                    "return_type": return_type,
                    "body": body,
                    "line_start": line_start,
                    "line_end": line_end,
                }
            )

    return functions


def main():
    if len(sys.argv) < 2:
        print("用法: python extract_functions.py <source_dir> [--output functions.json]")
        sys.exit(1)

    source_dir = sys.argv[1]
    output_file = "functions.json"

    if "--output" in sys.argv:
        idx = sys.argv.index("--output")
        if idx + 1 < len(sys.argv):
            output_file = sys.argv[idx + 1]

    if not os.path.isdir(source_dir):
        print(f"错误: 目录不存在: {source_dir}")
        sys.exit(1)

    c_files = find_c_files(source_dir)
    print(f"找到 {len(c_files)} 个 .c 文件")

    results = []
    total_funcs = 0

    for filepath in c_files:
        rel_path = os.path.relpath(filepath, os.path.dirname(source_dir))
        funcs = extract_functions(filepath)
        total_funcs += len(funcs)

        if funcs:
            results.append({"file": rel_path, "functions": funcs})
            print(f"  {rel_path}: {len(funcs)} 个函数")
            for func in funcs:
                print(f"    - {func['signature']}")

    # 写入 JSON
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n总计: {len(c_files)} 个文件, {total_funcs} 个函数")
    print(f"输出: {output_file}")


if __name__ == "__main__":
    main()
