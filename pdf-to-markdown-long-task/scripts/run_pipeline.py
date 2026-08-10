#!/usr/bin/env python3
"""
run_pipeline.py — Claude CLI 一句话入口。

职责：
1. 创建/复用虚拟环境
2. 安装 requirements.txt
3. 运行 convert_pdf_batch.py
4. 汇总 progress.json 与 table_review.json
5. 用清晰摘要和退出码反馈结果
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )


def quote_cmd(parts: list[str]) -> str:
    return " ".join(f'"{p}"' if " " in p else p for p in parts)


def venv_python_path(venv_dir: Path) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def ensure_venv(venv_dir: Path, python_bin: str) -> Path:
    py = venv_python_path(venv_dir)
    if py.is_file():
        return py

    proc = run([python_bin, "-m", "venv", str(venv_dir)])
    if proc.returncode != 0:
        raise RuntimeError(f"创建虚拟环境失败:\n{proc.stderr or proc.stdout}")
    if not py.is_file():
        raise RuntimeError(f"虚拟环境已创建，但未找到解释器: {py}")
    return py


def install_requirements(venv_python: Path, requirements: Path) -> None:
    proc = run([str(venv_python), "-m", "pip", "install", "-r", str(requirements)])
    if proc.returncode != 0:
        raise RuntimeError(f"安装依赖失败:\n{proc.stderr or proc.stdout}")


def print_step(title: str) -> None:
    print(f"\n== {title} ==", flush=True)


def load_json_if_exists(path: Path) -> dict | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def summarize(output_dir: Path) -> tuple[str, int]:
    progress_path = output_dir / "progress.json"
    review_path = output_dir / "table_review.json"
    progress = load_json_if_exists(progress_path) or {}
    review = load_json_if_exists(review_path) or {}

    completed = progress.get("completed_files", [])
    failed = progress.get("failed_files", [])
    review_tables = progress.get("review_tables", [])
    passed = review.get("passed")
    blocking = review.get("blocking_issues", [])

    lines = [
        "== 执行摘要 ==",
        f"输出目录: {output_dir}",
        f"已完成 PDF: {len(completed)}",
        f"失败 PDF: {len(failed)}",
        f"待复核表格: {len(review_tables)}",
        f"表格校验通过: {passed if passed is not None else 'unknown'}",
    ]

    if failed:
        lines.append("失败文件:")
        for item in failed[:10]:
            lines.append(f"- {item.get('rel_path')}: {item.get('error')}")

    if blocking:
        lines.append("阻塞性表格问题:")
        for issue in blocking[:10]:
            lines.append(f"- {issue}")
        return "\n".join(lines), 3

    if passed is False:
        return "\n".join(lines), 3
    return "\n".join(lines), 0


def main() -> int:
    skill_dir = Path(__file__).resolve().parents[1]
    scripts_dir = Path(__file__).resolve().parent
    requirements = skill_dir / "requirements.txt"
    convert_script = scripts_dir / "convert_pdf_batch.py"

    ap = argparse.ArgumentParser(description="One-shot PDF to Markdown pipeline for Claude CLI.")
    ap.add_argument("input_dir", type=Path, help="Directory containing PDF files")
    ap.add_argument("--output-dir", type=Path, default=None, help="Markdown output directory")
    ap.add_argument("--cache-dir", type=Path, default=None, help="Cache directory")
    ap.add_argument("--venv-dir", type=Path, default=Path(".venv-pdf-skill"), help="Virtualenv directory")
    ap.add_argument("--python", default="python3", help="Python used to create the virtualenv")
    ap.add_argument("--recursive", action="store_true", help="Recursively scan PDFs")
    ap.add_argument("--force", action="store_true", help="Force reconversion")
    ap.add_argument("--skip-install", action="store_true", help="Skip pip install")
    args = ap.parse_args()

    input_dir = args.input_dir.resolve()
    if not input_dir.is_dir():
        print(f"输入目录不存在: {input_dir}", file=sys.stderr)
        return 2

    output_dir = (args.output_dir or (input_dir / "md_out")).resolve()
    cache_dir = (args.cache_dir or (output_dir / ".cache")).resolve()
    venv_dir = args.venv_dir.resolve()

    print_step("准备环境")
    print(f"skill_dir: {skill_dir}", flush=True)
    print(f"venv_dir: {venv_dir}", flush=True)

    try:
        venv_python = ensure_venv(venv_dir, args.python)
        if not args.skip_install:
            print(f"安装依赖: {requirements}", flush=True)
            install_requirements(venv_python, requirements)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    convert_cmd = [
        str(venv_python),
        str(convert_script),
        str(input_dir),
        "--output-dir",
        str(output_dir),
        "--cache-dir",
        str(cache_dir),
    ]
    if args.recursive:
        convert_cmd.append("--recursive")
    if args.force:
        convert_cmd.append("--force")

    print_step("运行转换与校验")
    print(quote_cmd(convert_cmd), flush=True)
    proc = subprocess.run(convert_cmd, text=True, encoding="utf-8", errors="replace")

    summary, summary_code = summarize(output_dir)
    print()
    print(summary)

    if proc.returncode not in (0, 3):
        return proc.returncode
    return summary_code


if __name__ == "__main__":
    raise SystemExit(main())
