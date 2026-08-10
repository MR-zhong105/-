#!/usr/bin/env python3
"""
validate_tables.py — 对 Markdown 中的 HTML 表格做硬校验，输出结构化 review 结果。

用法:
    python validate_tables.py <file.md|directory> [--write-batch-json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


TABLE_PATTERN = re.compile(r"<table\b[^>]*>.*?</table>", re.DOTALL | re.IGNORECASE)
TR_PATTERN = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.DOTALL | re.IGNORECASE)
CELL_OPEN_PATTERN = re.compile(r"<t[dh]\b[^>]*>", re.IGNORECASE)
TH_PATTERN = re.compile(r"<th\b", re.IGNORECASE)
PAGE_COMMENT_PATTERN = re.compile(
    r"<!--\s*table\s+page=(\d+)\s+idx=(\d+)\s*-->", re.IGNORECASE
)


@dataclass
class TableReport:
    index: int
    page: int | None
    issues: list[str]
    confidence: float
    blocking: bool


def _strip_tags(fragment: str) -> str:
    return re.sub(r"<[^>]+>", " ", fragment, flags=re.DOTALL)


def _cell_text_lengths(tr_inner: str) -> list[int]:
    parts = re.split(
        r"(?=<t[dh]\b)", tr_inner, flags=re.IGNORECASE
    )
    lengths = []
    for p in parts:
        p = p.strip()
        if not p.startswith("<"):
            continue
        if not re.match(r"<t[dh]\b", p, re.IGNORECASE):
            continue
        inner = re.sub(r"^<t[dh]\b[^>]*>", "", p, count=1, flags=re.IGNORECASE)
        inner = re.sub(r"</t[dh]\s*>.*$", "", inner, count=1, flags=re.DOTALL | re.IGNORECASE)
        txt = _strip_tags(inner).strip()
        lengths.append(len(txt))
    return lengths


def analyze_table_html(table_html: str, table_index: int, page: int | None) -> TableReport:
    issues: list[str] = []
    confidence = 1.0

    trs = TR_PATTERN.findall(table_html)
    if not trs:
        issues.append("no_rows")
        return TableReport(
            index=table_index,
            page=page,
            issues=issues,
            confidence=0.0,
            blocking=True,
        )

    col_counts: list[int] = []
    empty_body_cells = 0
    body_cells = 0
    short_cells = 0
    header_row_has_th = False

    for ri, tr_inner in enumerate(trs):
        opens = CELL_OPEN_PATTERN.findall(tr_inner)
        col_counts.append(len(opens))
        is_header_row = ri == 0
        if is_header_row and TH_PATTERN.search(tr_inner):
            header_row_has_th = True
        lengths = _cell_text_lengths(tr_inner)
        for li, L in enumerate(lengths):
            if is_header_row:
                continue
            body_cells += 1
            if L == 0:
                empty_body_cells += 1
            if L == 1:
                short_cells += 1

    distinct_counts = set(col_counts)
    if len(distinct_counts) > 1:
        mn, mx = min(col_counts), max(col_counts)
        if mx - mn >= 1:
            issues.append("column_count_mismatch")
            confidence -= 0.35

    max_cols = max(col_counts) if col_counts else 0
    if max_cols >= 3 and not header_row_has_th:
        issues.append("no_header_row")
        confidence -= 0.15

    if body_cells > 0:
        empty_ratio = empty_body_cells / body_cells
        if empty_ratio > 0.45:
            issues.append("high_empty_cell_ratio")
            confidence -= 0.25
        if short_cells / body_cells > 0.35:
            issues.append("suspicious_short_cells")
            confidence -= 0.15

    confidence = max(0.0, min(1.0, confidence))
    blocking = "column_count_mismatch" in issues or confidence < 0.5
    return TableReport(
        index=table_index,
        page=page,
        issues=issues,
        confidence=round(confidence, 3),
        blocking=blocking,
    )


def _page_hint_before_table(md: str, table_start: int) -> int | None:
    window = md[max(0, table_start - 200) : table_start]
    matches = list(PAGE_COMMENT_PATTERN.finditer(window))
    if matches:
        return int(matches[-1].group(1))
    return None


def validate_markdown(md_path: Path) -> dict[str, Any]:
    text = md_path.read_text(encoding="utf-8", errors="replace")
    tables: list[TableReport] = []
    blocking_issues: list[str] = []

    offset = 0
    for idx, m in enumerate(TABLE_PATTERN.finditer(text)):
        table_html = m.group(0)
        page = _page_hint_before_table(text, m.start())
        rep = analyze_table_html(table_html, idx, page)
        tables.append(rep)
        if rep.blocking:
            blocking_issues.append(
                f"{md_path.name} table#{rep.index}: {','.join(rep.issues) or 'low_confidence'}"
            )

    passed = not blocking_issues and all(not t.blocking for t in tables)
    return {
        "markdown": md_path.name,
        "path": str(md_path),
        "passed": passed,
        "tables": [asdict(t) for t in tables],
        "blocking_issues": blocking_issues,
    }


def collect_markdown_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() == ".md" else []
    return sorted(target.glob("*.md"))


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate HTML tables inside Markdown exports.")
    ap.add_argument("target", type=Path, help="Markdown file or directory of .md files")
    ap.add_argument(
        "--write-batch-json",
        action="store_true",
        help="If target is a directory, write table_review.json there",
    )
    args = ap.parse_args()
    target: Path = args.target

    if not target.exists():
        print(f"Not found: {target}", file=sys.stderr)
        return 2

    files = collect_markdown_files(target)
    if not files:
        print("No .md files to validate.", file=sys.stderr)
        return 1

    results = [validate_markdown(f) for f in files]
    batch_passed = all(r["passed"] for r in results)
    all_blocking: list[str] = []
    for r in results:
        all_blocking.extend(r["blocking_issues"])

    out_obj = {
        "version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "markdown_dir": str(target if target.is_dir() else target.parent),
        "passed": batch_passed,
        "files": results,
        "blocking_issues": all_blocking,
    }

    if target.is_dir() and args.write_batch_json:
        batch_path = target / "table_review.json"
        batch_path.write_text(
            json.dumps(out_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Wrote {batch_path}")
    elif target.is_file():
        print(json.dumps(out_obj["files"][0], ensure_ascii=False, indent=2))

    return 0 if batch_passed else 3


if __name__ == "__main__":
    raise SystemExit(main())
