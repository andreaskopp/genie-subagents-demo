"""Renders the CX knowledge documents (PDF, DOCX, MD) into docs_volume/out/.

Usage: uv run python -m docs_volume.build_docs   # to preview the documents locally
The setup job (jobs/run_step.py docs) builds into a temporary folder and copies straight into the volume.
"""

from pathlib import Path

from docx import Document
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from docs_volume.content import DOCS, FAQ_MD, LOYALTY_DOCX

OUT = Path(__file__).with_name("out")
GREEN = colors.HexColor("#1F4D3A")

styles = getSampleStyleSheet()
TITLE = ParagraphStyle("t", parent=styles["Title"], textColor=GREEN, alignment=TA_LEFT, fontSize=18, leading=22)
META = ParagraphStyle("m", parent=styles["Normal"], textColor=colors.HexColor("#555555"), fontSize=9, leading=12)
H = ParagraphStyle("h", parent=styles["Heading2"], textColor=GREEN, fontSize=12.5, spaceBefore=10)
P = ParagraphStyle("p", parent=styles["BodyText"], fontSize=10, leading=14)
CELL = ParagraphStyle("c", parent=P, fontSize=9, leading=11.5)


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.drawString(0.8 * inch, 0.5 * inch, "Ridgeline Outdoor Co. - synthetic demo document")
    canvas.drawRightString(7.7 * inch, 0.5 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(out, name, title, meta, sections):
    doc = SimpleDocTemplate(str(out / name), pagesize=LETTER, leftMargin=0.8 * inch, rightMargin=0.8 * inch,
                            topMargin=0.8 * inch, bottomMargin=0.8 * inch, title=title, author="Ridgeline Outdoor Co.")
    flow = [Paragraph("RIDGELINE OUTDOOR CO.", META), Paragraph(title, TITLE)]
    flow += [Paragraph(m, META) for m in meta] + [Spacer(1, 10)]
    for heading, blocks in sections:
        flow.append(Paragraph(heading, H))
        for b in blocks:
            if isinstance(b, str):
                flow.append(Paragraph(b, P))
            elif b[0] == "bullets":
                flow.append(ListFlowable([ListItem(Paragraph(x, P), leftIndent=12) for x in b[1]], bulletType="bullet",
                                         start="-", leftIndent=12))
            elif b[0] == "table":
                rows = [[Paragraph(str(c), CELL) for c in r] for r in b[1]]
                t = Table(rows, repeatRows=1, hAlign="LEFT")
                t.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6EFEA")),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B5C4BC")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]))
                flow += [Spacer(1, 4), t]
            flow.append(Spacer(1, 6))
    doc.build(flow, onFirstPage=_footer, onLaterPages=_footer)


def build_docx(out):
    d = Document()
    for text, kind in LOYALTY_DOCX:
        if kind is None:
            d.add_heading(text, level=0)
        elif kind == "h":
            d.add_heading(text, level=1)
        else:
            d.add_paragraph(text)
    d.save(out / "Ridgeline_Loyalty_Program_Terms.docx")


def main(out: Path = OUT):
    out.mkdir(exist_ok=True)
    for name, title, meta, sections in DOCS:
        build_pdf(out, name, title, meta, sections)
    build_docx(out)
    (out / "Customer_Care_FAQ.md").write_text(FAQ_MD)
    print("\n".join(sorted(p.name for p in out.iterdir())))


if __name__ == "__main__":
    main()
