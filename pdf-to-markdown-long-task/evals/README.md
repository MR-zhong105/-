# Eval Suites

`smoke.yaml` is the committed end-to-end verification suite for this skill.

It copies `fixtures/sample_table.pdf` into a temporary input directory, runs
`scripts/run_pipeline.py`, and asserts the task contract with deterministic
checks:

- `sample_table.md` exists and contains the expected title/source/table markup
- `progress.json` records at least one completed file
- `table_review.json` exists and reports `passed: true`

Run it with:

```bash
go run . verify embedded/skills/pdf-to-markdown-long-task --suite smoke
```
