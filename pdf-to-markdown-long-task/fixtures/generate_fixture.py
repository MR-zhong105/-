#!/usr/bin/env python3
"""Generate a small PDF with a vector table for pdfplumber smoke tests."""

from __future__ import annotations

import sys
from pathlib import Path


def main() -> int:
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle
    except ImportError:
        print("Install reportlab: pip install reportlab", file=sys.stderr)
        return 2

    out = Path(__file__).resolve().parent / "sample_table.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=letter, title="Fixture")
    data = [
        ["Name", "Value"],
        ["Alpha", "100"],
        ["Beta", "200"],
        ["Gamma", "300"],
    ]
    t = Table(data, colWidths=[200, 80])
    t.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ]
        )
    )
    story = [t, Spacer(1, 24)]
    doc.build(story)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
