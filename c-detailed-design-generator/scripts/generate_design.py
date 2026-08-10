#!/usr/bin/env python3
"""
generate_design.py — 结合 Source.md + .c 源码，按模板格式生成详细设计文档。

用法:
    python generate_design.py <source_md> <functions_json> [--output DetailedDesign.md] [--module Damping]

支持检查点恢复：如果 progress.json 存在，从上次中断处继续。
"""

import json
import os
import re
import sys
from datetime import datetime


def parse_source_md(source_md_path: str) -> dict:
    """解析 Source.md，按函数名建立索引。

    返回: {函数名: {description, params_table, call_graph, return_value}}
    """
    with open(source_md_path, "r", encoding="utf-8") as f:
        content = f.read()

    index = {}
    # 按 "## 函数签名" 分割
    sections = re.split(r"## 函数文档\s*\n", content)

    for section in sections:
        if not section.strip():
            continue

        # 提取函数签名
        sig_match = re.search(r"## 函数签名\s*\n\s*(\S+)", section)
        if not sig_match:
            # 尝试直接从内容中找函数名
            name_match = re.search(r"^(\w+)\(\)", section, re.MULTILINE)
            if not name_match:
                continue
            func_name = name_match.group(1)
        else:
            func_name = sig_match.group(1).strip()

        entry = {
            "description": "",
            "params_table": "",
            "call_graph": "",
            "return_value": "",
        }

        # 提取单元描述
        desc_match = re.search(
            r"## 单元描述\s*\n(.*?)(?=\n## |\n\| 方向|\Z)", section, re.DOTALL
        )
        if desc_match:
            entry["description"] = desc_match.group(1).strip()

        # 提取参数说明表
        params_match = re.search(
            r"## 参数说明\s*\n(.*?)(?=\n## |\Z)", section, re.DOTALL
        )
        if params_match:
            entry["params_table"] = params_match.group(1).strip()
        else:
            # 尝试直接找表格（有些函数描述后直接跟表格）
            table_match = re.search(
                r"(\| 方向.*?\n(?:\|.*\n)*)", section, re.DOTALL
            )
            if table_match:
                entry["params_table"] = table_match.group(1).strip()

        # 提取调用关系
        call_match = re.search(
            r"## 单元调用关系\s*\n(.*?)(?=\n## |\n[A-Z]|\Z)", section, re.DOTALL
        )
        if call_match:
            entry["call_graph"] = call_match.group(1).strip()
        else:
            # 尝试找 mermaid 块
            mermaid_match = re.search(
                r"(```mermaid\s*\n.*?```)", section, re.DOTALL
            )
            if mermaid_match:
                entry["call_graph"] = mermaid_match.group(1).strip()

        # 提取返回值
        ret_match = re.search(r"## 返回值\s*\n(.*?)(?=\n## |\Z)", section, re.DOTALL)
        if ret_match:
            entry["return_value"] = ret_match.group(1).strip()

        index[func_name] = entry

    return index


def convert_params_table(params_table: str, func_name: str) -> str:
    """将 Source.md 的参数表转换为模板格式。

    Source.md: | 方向 | 变量名 | 所在函数名 | 变量描述 | 数据类型 | 取值范围 | 单位 |
    模板:      | 输入/输出 | 接口 | 相关组件 | 接口描述 | 数据类型 | 范围 | 单位 |
    """
    if not params_table:
        return f"| 输入/输出 | 接口 | 相关组件 | 接口描述 | 数据类型 | 范围 | 单位 |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"

    lines = params_table.strip().split("\n")
    result_lines = []

    # 替换表头
    header = "| 输入/输出 | 接口 | 相关组件 | 接口描述 | 数据类型 | 范围 | 单位 |"
    separator = "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |"
    result_lines.append(header)
    result_lines.append(separator)

    for line in lines:
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.split("|")]
        # 去掉首尾空元素
        cells = [c for c in cells if c or cells.index(c) not in (0, len(cells) - 1)]
        if len(cells) < 2:
            continue

        # 跳过原始表头和分隔线
        if cells[0] in ("方向", ":---", "---"):
            continue
        if all(c.startswith(":") or c.startswith("-") for c in cells):
            continue

        # 映射方向
        direction = cells[0] if len(cells) > 0 else ""
        if direction == "内部":
            direction = "内部"
        elif direction == "宏常量":
            direction = "标定量"

        result_cells = [
            direction,
            cells[1] if len(cells) > 1 else "",
            cells[2] if len(cells) > 2 else func_name,
            cells[3] if len(cells) > 3 else "",
            cells[4] if len(cells) > 4 else "",
            cells[5] if len(cells) > 5 else "",
            cells[6] if len(cells) > 6 else "",
        ]
        result_lines.append("| " + " | ".join(result_cells) + " |")

    return "\n".join(result_lines)


def generate_function_doc(
    func_name: str,
    source_entry: dict,
    chapter_num: int,
    section_num: int,
    is_sub: bool = False,
    parent_section: str = "",
) -> str:
    """为单个函数生成模板格式的详细设计文档。"""
    lines = []

    if is_sub and parent_section:
        prefix = f"{parent_section}.{section_num}"
        heading = "####"
        sub_heading = "#####"
    else:
        prefix = f"4.{chapter_num}"
        heading = "###"
        sub_heading = "####"

    # 函数标题
    lines.append(f"{heading} {prefix}. {func_name}()")
    lines.append("")

    # 单元描述
    lines.append(f"{sub_heading} {prefix}.1. 单元描述")
    lines.append("")
    if source_entry and source_entry.get("description"):
        lines.append(source_entry["description"])
    else:
        lines.append(f"*{func_name}() 的详细描述待补充。*")
    lines.append("")

    # 单元调用关系
    lines.append(f"{sub_heading} {prefix}.2. 单元调用关系")
    lines.append("")
    if source_entry and source_entry.get("call_graph"):
        call_graph = source_entry["call_graph"]
        if "```mermaid" not in call_graph:
            lines.append("```mermaid")
            lines.append("graph LR")
            lines.append(f"    {func_name}")
            lines.append("```")
        else:
            lines.append(call_graph)
    else:
        lines.append("```mermaid")
        lines.append("graph LR")
        lines.append(f"    {func_name}")
        lines.append("```")
    lines.append("")

    # 接口信号
    lines.append(f"{sub_heading} {prefix}.3. 接口信号")
    lines.append("")
    if source_entry and source_entry.get("params_table"):
        lines.append(convert_params_table(source_entry["params_table"], func_name))
    else:
        lines.append(
            "| 输入/输出 | 接口 | 相关组件 | 接口描述 | 数据类型 | 范围 | 单位 |"
        )
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
        lines.append(f"| - | - | {func_name} | *待补充* | - | - | - |")
    lines.append("")

    return "\n".join(lines)


def generate_header(module_name: str, file_func_map: list[dict]) -> str:
    """生成文档头部（软件单元设计章节）。"""
    lines = []
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines.append(f"# {module_name}")
    lines.append("## Detailed Software Design Document")
    lines.append("")
    lines.append(f"生成时间：{now}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 3. 软件单元设计")
    lines.append("")
    lines.append(f"### 3.1. {module_name}")
    lines.append("")
    lines.append("| 文件 | 函数 |")
    lines.append("| :--- | :--- |")

    for entry in file_func_map:
        filename = os.path.basename(entry["file"])
        funcs = entry["functions"]
        if funcs:
            lines.append(f"| {filename} | {funcs[0]['name']}() |")
            for func in funcs[1:]:
                lines.append(f"|  | └─ {func['name']}() |")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 4. 详细设计描述")
    lines.append("")
    lines.append("本章节使用以下颜色编码区分不同类型的变量和参数：")
    lines.append("")
    lines.append("| 颜色标识 | 类型 | 示例 |")
    lines.append("| :--- | :--- | :--- |")
    lines.append(
        '| <span style="color:blue">蓝色</span> | 全局变量 / 参数 | <span style="color:blue">var_xxx.Speed</span> |'
    )
    lines.append(
        '| <span style="color:purple">紫色</span> | 标定量 | <span style="color:purple">***VEH_SPD_FLT_TIME_CONST***</span> |'
    )
    lines.append(
        '| <span style="color:red">红色</span> | 状态机 | <span style="color:red">*UNAVAILABLE*</span> |'
    )
    lines.append("")

    return "\n".join(lines)


def load_progress(progress_path: str) -> dict:
    """加载检查点进度。"""
    if os.path.exists(progress_path):
        with open(progress_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def save_progress(progress_path: str, progress: dict):
    """保存检查点进度。"""
    with open(progress_path, "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)


def main():
    if len(sys.argv) < 3:
        print(
            "用法: python generate_design.py <source_md> <functions_json> "
            "[--output DetailedDesign.md] [--module Damping]"
        )
        sys.exit(1)

    source_md_path = sys.argv[1]
    functions_json_path = sys.argv[2]
    output_file = "DetailedDesign.md"
    module_name = "Module"
    progress_path = "progress.json"

    # 解析可选参数
    args = sys.argv[3:]
    i = 0
    while i < len(args):
        if args[i] == "--output" and i + 1 < len(args):
            output_file = args[i + 1]
            i += 2
        elif args[i] == "--module" and i + 1 < len(args):
            module_name = args[i + 1]
            i += 2
        elif args[i] == "--progress" and i + 1 < len(args):
            progress_path = args[i + 1]
            i += 2
        else:
            i += 1

    print("=" * 60)
    print("C 函数详细设计文档生成器")
    print("=" * 60)
    print(f"Source.md:      {source_md_path}")
    print(f"Functions JSON: {functions_json_path}")
    print(f"Output:         {output_file}")
    print(f"Module:         {module_name}")
    print("=" * 60)

    # 加载函数列表
    with open(functions_json_path, "r", encoding="utf-8") as f:
        file_func_map = json.load(f)

    # 解析 Source.md
    source_index = {}
    if os.path.exists(source_md_path):
        source_index = parse_source_md(source_md_path)
        print(f"从 Source.md 解析了 {len(source_index)} 个函数描述")
    else:
        print(f"警告: Source.md 不存在: {source_md_path}")

    # 收集所有函数
    all_functions = []
    for entry in file_func_map:
        for func in entry["functions"]:
            all_functions.append(
                {"name": func["name"], "file": entry["file"], "func": func}
            )

    print(f"总计 {len(all_functions)} 个函数待处理")

    # 检查恢复点
    progress = load_progress(progress_path)
    completed_names = set()
    if progress and progress.get("completed"):
        completed_names = set(progress["completed"])
        print(f"检测到检查点: 已完成 {len(completed_names)} 个函数，继续处理...")
    else:
        progress = {
            "total_functions": len(all_functions),
            "completed": [],
            "pending": [f["name"] for f in all_functions],
            "output_file": output_file,
        }

    # 如果是全新开始，先写文档头部
    if not completed_names:
        header = generate_header(module_name, file_func_map)
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(header + "\n")
        print("已生成文档头部")

    # 逐函数生成
    chapter_num = 1
    for func_info in all_functions:
        func_name = func_info["name"]

        if func_name in completed_names:
            chapter_num += 1
            continue

        # 查找 Source.md 中的描述
        source_entry = source_index.get(func_name, None)

        # 生成文档
        doc = generate_function_doc(func_name, source_entry, chapter_num, 0)

        # 追加写入
        with open(output_file, "a", encoding="utf-8") as f:
            f.write(doc + "\n---\n\n")

        # 更新进度
        progress["completed"].append(func_name)
        if func_name in progress["pending"]:
            progress["pending"].remove(func_name)
        save_progress(progress_path, progress)

        done = len(progress["completed"])
        total = progress["total_functions"]
        print(f"  [{done}/{total}] ✓ {func_name}")

        # 每 3 个函数报告一次进度
        if done % 3 == 0:
            pct = done / total * 100
            print(f"  [进度] 已完成 {done}/{total} 个函数 ({pct:.0f}%)")

        chapter_num += 1

    print()
    print("=" * 60)
    print(f"✓ 详细设计文档生成完成！")
    print(f"  - 处理函数: {len(progress['completed'])} 个")
    print(f"  - 输出文件: {output_file}")
    print("=" * 60)

    # 清理 progress.json（全部完成后）
    if not progress["pending"]:
        os.remove(progress_path)
        print("已清理检查点文件")


if __name__ == "__main__":
    main()
