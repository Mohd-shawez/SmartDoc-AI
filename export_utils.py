from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.units import mm
import re


def create_notes_pdf(title, content):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#2563eb"),
        spaceAfter=20
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        leading=16,
        spaceAfter=8
    )

    elements = [
        Paragraph(escape(title), title_style),
        Spacer(1, 10)
    ]

    for line in content.splitlines():

        line = line.strip()

        if not line:
            elements.append(Spacer(1, 5))
            continue

        if line.startswith("# "):
            elements.append(
                Paragraph(
                    escape(line[2:]),
                    styles["Heading1"]
                )
            )

        elif line.startswith("## "):
            elements.append(
                Paragraph(
                    escape(line[3:]),
                    styles["Heading2"]
                )
            )

        else:
            safe_line = escape(line)

            safe_line = re.sub(
                r"\*\*(.*?)\*\*",
                r"<b>\1</b>",
                safe_line
            )

            elements.append(
                Paragraph(safe_line, body_style)
            )

    pdf.build(elements)

    return buffer.getvalue()