#!/usr/bin/env python3
"""
convert_pdf_batch.py — 批量 PDF → Markdown，带 progress.json、内容哈希缓存、表格 HTML 嵌入与校验钩子。

用法:
    python convert_pdf_batch.py <input_dir> [--output-dir DIR] [--cache-dir DIR] [--force] [--recursive]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None  # type: ignore

try:
    import pdfplumber
except ImportError:
    pdfplumber = None  # type: ignore


_HASH_CHUNK = 65536


def compute_file_hash(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(_HASH_CHUNK)
            if not chunk:
                break
            sha.update(chunk)
    return sha.hexdigest()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def html_escape_cell(val: Any) -> str:
    if val is None:
        return ""
    import html as html_mod

    return html_mod.escape(str(val).strip())


def table_to_html(
    table: list[list[Any | None]], page_num: int, table_idx: int
) -> tuple[str, float, list[str]]:
    """Returns (html, confidence 0..1, heuristic issues)."""
    issues: list[str] = []
    if not table:
        return "", 1.0, issues

    max_cols = max(len(row) for row in table)
    rows_html: list[str] = []
    nonempty = 0
    total = 0

    for ri, row in enumerate(table):
        cells = list(row) + [None] * (max_cols - len(row))
        tag = "th" if ri == 0 else "td"
        parts: list[str] = []
        for c in cells:
            total += 1
            if c is not None and str(c).strip():
                nonempty += 1
            parts.append(f"<{tag}>{html_escape_cell(c)}</{tag}>")
        rows_html.append("<tr>" + "".join(parts) + "</tr>")

    if total == 0:
        return "", 1.0, issues

    confidence = nonempty / total
    if confidence < 0.55:
        issues.append("high_empty_cell_ratio")

    comment = f"<!-- table page={page_num} idx={table_idx} -->\n"
    html = (
        comment
        + '<table border="1" style="border-collapse:collapse;">\n'
        + "\n".join(rows_html)
        + "\n</table>"
    )
    return html, confidence, issues


def is_probably_scanned_fitz(page: Any) -> bool:
    text = (page.get_text("text") or "").strip()
    if len(text) >= 120:
        return False
    try:
        imgs = page.get_images(full=True) or []
    except Exception:
        imgs = []
    return len(imgs) > 0


def extract_pdf_to_markdown(pdf_path: Path) -> tuple[str, list[dict[str, Any]]]:
    """
    Returns full markdown body and a list of per-table meta:
    {page, idx, confidence, issues[]}
    """
    if fitz is None or pdfplumber is None:
        raise RuntimeError("Please install pymupdf and pdfplumber (see skill reference.md).")

    doc = fitz.open(pdf_path)
    lines: list[str] = [f"# {pdf_path.stem}", "", f"*Source: `{pdf_path.name}`*", ""]

    table_metas: list[dict[str, Any]] = []

    with pdfplumber.open(pdf_path) as plumber:
        n = min(doc.page_count, len(plumber.pages))
        for i in range(n):
            page_fitz = doc[i]
            pnum = i + 1
            lines.append(f"\n## Page {pnum}\n")

            if is_probably_scanned_fitz(page_fitz):
                lines.append(
                    "\n> **OCR_FALLBACK**: 本页文本极少且存在位图，可能为扫描页。"
                    "请使用 ocrmypdf 或视觉 OCR 管线预处理后再转换。\n\n"
                )

            body = page_fitz.get_text("text") or ""
            if body.strip():
                lines.append(body.strip())
                lines.append("")

            plumber_page = plumber.pages[i]
            try:
                tables = plumber_page.extract_tables() or []
            except Exception as exc:  # noqa: BLE001
                tables = []
                lines.append(f"\n> **TABLE_EXTRACT_ERROR**: {exc}\n")

            for ti, table in enumerate(tables):
                if not table:
                    continue
                if not any(
                    cell is not None and str(cell).strip() for row in table for cell in row
                ):
                    continue
                html, conf, issues = table_to_html(table, pnum, ti)
                lines.append(html)
                lines.append("")
                table_metas.append(
                    {
                        "page": pnum,
                        "idx": ti,
                        "confidence": round(conf, 4),
                        "issues": issues,
                    }
                )

        if doc.page_count > n:
            lines.append(
                f"\n> **WARN**: PyMuPDF 页数与 pdfplumber 不一致，已处理前 {n} 页。\n"
            )
        if len(plumber.pages) > n:
            lines.append(
                f"\n> **WARN**: pdfplumber 额外页面已忽略（仅处理前 {n} 页）。\n"
            )

    doc.close()
    return "\n".join(lines).strip() + "\n", table_metas


def load_progress(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {
            "version": 1,
            "input_dir": "",
            "output_dir": "",
            "cache_dir": "",
            "pending_files": [],
            "completed_files": [],
            "failed_files": [],
            "review_tables": [],
            "current_file": None,
        }
    return json.loads(path.read_text(encoding="utf-8"))


def save_progress(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rel_pos(base: Path, p: Path) -> str:
    try:
        return str(p.resolve().relative_to(base.resolve()))
    except ValueError:
        return p.name


def discover_pdfs(input_dir: Path, recursive: bool) -> list[Path]:
    if recursive:
        found = {*input_dir.rglob("*.pdf"), *input_dir.rglob("*.PDF")}
    else:
        found = {*input_dir.glob("*.pdf"), *input_dir.glob("*.PDF")}
    return sorted(found, key=lambda p: str(p).lower())


def run_validate_on_file(validate_script: Path, md_path: Path) -> dict[str, Any]:
    proc = subprocess.run(
        [sys.executable, str(validate_script), str(md_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    raw = (proc.stdout or "").strip()
    if not raw:
        return {
            "markdown": md_path.name,
            "passed": False,
            "tables": [],
            "blocking_issues": ["validate_empty_output"],
        }
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "markdown": md_path.name,
            "passed": False,
            "tables": [],
            "blocking_issues": [f"validate_json_error:{raw[:120]}"],
        }


def merge_file_review(
    progress: dict[str, Any],
    pdf_rel: str,
    out_md: str,
    table_metas: list[dict[str, Any]],
    val: dict[str, Any],
) -> None:
    """Update progress['review_tables'] from extraction meta + validate_tables JSON."""
    review = progress.setdefault("review_tables", [])
    # Drop previous entries for this pdf
    review[:] = [x for x in review if x.get("source_pdf") != pdf_rel]

    blocking = val.get("blocking_issues") or []
    for t in val.get("tables") or []:
        if t.get("blocking") or t.get("confidence", 1.0) < 0.85:
            review.append(
                {
                    "source_pdf": pdf_rel,
                    "output_md": out_md,
                    "table_index": t.get("index"),
                    "page": t.get("page"),
                    "issues": t.get("issues", []),
                    "confidence": t.get("confidence"),
                }
            )
    # Low confidence from extraction heuristics
    for meta in table_metas:
        if meta.get("confidence", 1.0) < 0.6 or meta.get("issues"):
            review.append(
                {
                    "source_pdf": pdf_rel,
                    "output_md": out_md,
                    "table_index": meta.get("idx"),
                    "page": meta.get("page"),
                    "issues": list(meta.get("issues", [])) + ["low_extractor_confidence"],
                    "confidence": meta.get("confidence"),
                }
            )

    if blocking:
        for b in blocking:
            review.append(
                {
                    "source_pdf": pdf_rel,
                    "output_md": out_md,
                    "table_index": None,
                    "page": None,
                    "issues": [b],
                    "confidence": 0.0,
                }
            )


def table_status_from_validation(val: dict[str, Any], table_metas: list[dict[str, Any]]) -> str:
    if not val.get("passed", False):
        return "needs_review"
    if any(m.get("confidence", 1.0) < 0.85 for m in table_metas):
        return "needs_review"
    if any(m.get("issues") for m in table_metas):
        return "needs_review"
    return "ok"


def main() -> int:
    ap = argparse.ArgumentParser(description="Batch convert PDF to Markdown with checkpoints.")
    ap.add_argument("input_dir", type=Path, help="Directory containing PDF files")
    ap.add_argument("--output-dir", type=Path, default=None, help="Markdown output directory")
    ap.add_argument("--cache-dir", type=Path, default=None, help="Content-hash cache directory")
    ap.add_argument("--force", action="store_true", help="Reconvert even if completed / cache hit")
    ap.add_argument("--recursive", action="store_true", help="Recurse into subdirectories")
    ap.add_argument("--limit", type=int, default=0, help="Process at most N files (debug)")
    args = ap.parse_args()

    if fitz is None or pdfplumber is None:
        print("Missing dependency: pip install pymupdf pdfplumber", file=sys.stderr)
        return 2

    input_dir = args.input_dir.resolve()
    if not input_dir.is_dir():
        print(f"Not a directory: {input_dir}", file=sys.stderr)
        return 2

    output_dir = (args.output_dir or (input_dir / "md_out")).resolve()
    cache_dir = (args.cache_dir or (output_dir / ".cache")).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    progress_path = output_dir / "progress.json"
    progress = load_progress(progress_path)
    progress["input_dir"] = str(input_dir)
    progress["output_dir"] = str(output_dir)
    progress["cache_dir"] = str(cache_dir)

    validate_script = Path(__file__).resolve().parent / "validate_tables.py"

    pdfs = discover_pdfs(input_dir, args.recursive)
    if args.limit and args.limit > 0:
        pdfs = pdfs[: args.limit]

    rel_list = [rel_pos(input_dir, p) for p in pdfs]
    _done = {c.get("rel_path") for c in progress.get("completed_files", [])}
    progress["pending_files"] = [r for r in rel_list if r not in _done]
    save_progress(progress_path, progress)

    completed = {c["rel_path"]: c for c in progress.get("completed_files", [])}

    processed = 0
    for pdf_path in pdfs:
        pdf_rel = rel_pos(input_dir, pdf_path)
        progress["current_file"] = pdf_rel
        save_progress(progress_path, progress)

        sha = compute_file_hash(pdf_path)
        out_md_path = output_dir / f"{pdf_path.stem}.md"
        cache_md = cache_dir / f"{sha}.md"

        prev = completed.get(pdf_rel)
        if (
            not args.force
            and prev
            and prev.get("sha256") == sha
            and out_md_path.is_file()
        ):
            print(f"[skip] {pdf_rel} (unchanged)")
            continue

        if not args.force and cache_md.is_file():
            shutil.copy2(cache_md, out_md_path)
            val = run_validate_on_file(validate_script, out_md_path)
            table_metas: list[dict[str, Any]] = []
            merge_file_review(progress, pdf_rel, out_md_path.name, table_metas, val)
            entry = {
                "rel_path": pdf_rel,
                "sha256": sha,
                "output_md": out_md_path.name,
                "completed_at": _now_iso(),
                "table_status": table_status_from_validation(val, table_metas),
            }
            completed[pdf_rel] = entry
            progress["completed_files"] = list(completed.values())
            progress["pending_files"] = [r for r in rel_list if r not in completed]
            save_progress(progress_path, progress)
            print(f"[cache-hit] {pdf_rel} -> {out_md_path.name}")
            processed += 1
            continue

        try:
            md_body, table_metas = extract_pdf_to_markdown(pdf_path)
        except Exception as exc:  # noqa: BLE001
            failed = progress.setdefault("failed_files", [])
            failed.append({"rel_path": pdf_rel, "error": str(exc), "at": _now_iso()})
            save_progress(progress_path, progress)
            print(f"[fail] {pdf_rel}: {exc}", file=sys.stderr)
            continue

        out_md_path.write_text(md_body, encoding="utf-8")
        shutil.copy2(out_md_path, cache_md)

        val = run_validate_on_file(validate_script, out_md_path)
        merge_file_review(progress, pdf_rel, out_md_path.name, table_metas, val)

        entry = {
            "rel_path": pdf_rel,
            "sha256": sha,
            "output_md": out_md_path.name,
            "completed_at": _now_iso(),
            "table_status": table_status_from_validation(val, table_metas),
        }
        completed[pdf_rel] = entry
        progress["completed_files"] = list(completed.values())
        progress["pending_files"] = [r for r in rel_list if r not in completed]
        save_progress(progress_path, progress)
        print(f"[ok] {pdf_rel} -> {out_md_path.name} ({entry['table_status']})")
        processed += 1

    progress["current_file"] = None
    save_progress(progress_path, progress)

    # Batch table_review.json for the whole output directory
    vr = subprocess.run(
        [sys.executable, str(validate_script), str(output_dir), "--write-batch-json"],
        check=False,
    )

    print(f"Done. Processed {processed} file(s). Output: {output_dir}")
    # validate_tables.py: 0 = all pass, 3 = table issues, 1 = no md files, 2 = missing path
    if vr.returncode == 3:
        print("Table validation reported issues — see table_review.json.", file=sys.stderr)
    return vr.returncode


if __name__ == "__main__":
    raise SystemExit(main())
