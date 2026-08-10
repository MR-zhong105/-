# PDF 转 Markdown 长任务 — 参考

## Python 依赖

```bash
pip install pymupdf pdfplumber
```

可选（更强表格抽取，需系统安装 Ghostscript 等）：

```bash
pip install "camelot-py[cv]"
```

## Claude CLI 一键入口

推荐由 Claude CLI 直接执行：

```bash
python3 embedded/skills/pdf-to-markdown-long-task/scripts/run_pipeline.py \
  "/path/to/pdfs" \
  --output-dir "/path/to/md_out"
```

`run_pipeline.py` 会自动：

- 创建或复用 `.venv-pdf-skill`
- 安装 `requirements.txt`
- 调用 `convert_pdf_batch.py`
- 再次调用 `validate_tables.py --write-batch-json`
- 汇总 `progress.json` 和 `table_review.json`
- 以退出码表示最终状态

退出码约定：

- `0`：转换成功，表格校验全部通过
- `3`：已生成结果，但存在表格问题，需要人工复核
- `2`：输入路径不存在或依赖准备失败
- 其他：子流程执行失败

常用参数：

- `--output-dir`：指定 Markdown 输出目录
- `--cache-dir`：指定内容哈希缓存目录
- `--venv-dir`：指定虚拟环境目录，默认 `<cwd>/.venv-pdf-skill`
- `--recursive`：递归搜索 PDF
- `--force`：即使有缓存或完成记录也重跑
- `--skip-install`：跳过依赖安装，适合已准备好环境的机器
- `--python`：指定创建 venv 用的 Python 解释器

## `progress.json` 结构（v1）

```json
{
  "version": 1,
  "input_dir": "/abs/path",
  "output_dir": "/abs/path/md_out",
  "cache_dir": "/abs/path/md_out/.cache",
  "pending_files": ["b.pdf"],
  "completed_files": [
    {
      "rel_path": "a.pdf",
      "sha256": "...",
      "output_md": "a.md",
      "completed_at": "ISO8601",
      "table_status": "ok|needs_review"
    }
  ],
  "failed_files": [{"rel_path": "x.pdf", "error": "..."}],
  "review_tables": [
    {
      "source_pdf": "a.pdf",
      "output_md": "a.md",
      "table_index": 0,
      "page": 2,
      "issues": ["high_empty_cell_ratio"],
      "confidence": 0.72
    }
  ],
  "current_file": null
}
```

- 重新运行时：已完成且 `sha256` 与当前文件一致则跳过（除非 `--force`）。
- `review_tables` 汇总仍待人工或二次管线处理的表格。

## `table_review.json` 结构

由 `validate_tables.py --write-batch-json` 写入 `output_dir/table_review.json`：

```json
{
  "version": 1,
  "generated_at": "ISO8601",
  "markdown_dir": "...",
  "passed": false,
  "files": [
    {
      "markdown": "a.md",
      "tables": [{"index": 0, "page": null, "issues": [], "confidence": 1.0}]
    }
  ],
  "blocking_issues": ["a.md table#0: column_count_mismatch"]
}
```

## 表格校验规则（`validate_tables.py`）

- **column_count_mismatch**：各行有效单元格数（按 `<td`/`th` 计数，粗略忽略 `colspan`）不一致。
- **high_empty_cell_ratio**：非表头行中空单元超过比例阈值。
- **suspicious_short_cells**：大量单元仅 1 个字符（疑似截断，启发式）。
- **no_header_row**：首行无 `<th>` 且列数较多（启发式）。

低置信度或存在 blocking issue 时，转换脚本会将该文件的 `table_status` 标为 `needs_review`。

## OCR / 扫描件

1. 预处理：`ocrmypdf --deskew --rotate-pages input.pdf searchable.pdf`
2. 再对 `searchable.pdf` 运行 `convert_pdf_batch.py`。

或使用 PaddleOCR-VL 等视觉模型产出 HTML/Markdown 后，仍应用 `validate_tables.py` 做硬闸门。

## Fixture 与自测

```bash
python3 embedded/skills/pdf-to-markdown-long-task/fixtures/generate_fixture.py
python3 embedded/skills/pdf-to-markdown-long-task/scripts/run_pipeline.py \
  embedded/skills/pdf-to-markdown-long-task/fixtures \
  --output-dir embedded/skills/pdf-to-markdown-long-task/fixtures/_md_out \
  --force
```
