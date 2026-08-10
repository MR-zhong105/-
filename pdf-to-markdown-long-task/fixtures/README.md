# Fixtures

- `generate_fixture.py`：生成 `sample_table.pdf`（需 `pip install reportlab`）。
- 可将生成的 PDF 提交到仓库，便于 CI 仅安装 `pymupdf` + `pdfplumber` 即可跑转换脚本。

## 生成

```bash
pip install reportlab
python embedded/skills/pdf-to-markdown-long-task/fixtures/generate_fixture.py
```
