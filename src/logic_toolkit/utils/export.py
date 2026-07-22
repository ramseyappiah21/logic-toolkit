"""Export helpers (CSV / PDF / plain text)."""

from __future__ import annotations

from pathlib import Path

from ..modules.truth_table import TruthTableResult, truth_table_to_csv


def export_csv(result: TruthTableResult, path: str | Path) -> Path:
    path = Path(path)
    path.write_text(truth_table_to_csv(result), encoding="utf-8")
    return path


def export_text(content: str, path: str | Path) -> Path:
    path = Path(path)
    path.write_text(content, encoding="utf-8")
    return path


def export_pdf(title: str, body_lines: list[str], path: str | Path) -> Path:
    """Export a simple multi-line PDF using reportlab."""
    path = Path(path)
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
    except ImportError as exc:
        raise RuntimeError(
            "reportlab is required for PDF export. Install via: pip install reportlab"
        ) from exc

    c = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4
    y = height - 50
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, title[:90])
    y -= 28
    c.setFont("Courier", 9)
    for line in body_lines:
        if y < 50:
            c.showPage()
            c.setFont("Courier", 9)
            y = height - 50
        # Wrap long lines
        chunk = line
        while chunk:
            c.drawString(50, y, chunk[:95])
            chunk = chunk[95:]
            y -= 12
    c.save()
    return path


def truth_table_pdf(result: TruthTableResult, path: str | Path) -> Path:
    headers = result.variables + [result.formula]
    lines = [" | ".join(headers), "-" * 60]
    for row in result.rows:
        cells = [("T" if row[v] else "F") for v in result.variables]
        cells.append("T" if row["result"] else "F")
        lines.append(" | ".join(cells))
    lines.append("")
    lines.append(f"Classification: {result.classification}")
    lines.append(result.explanation)
    return export_pdf(f"Truth Table – {result.formula}", lines, path)
