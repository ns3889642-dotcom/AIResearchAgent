from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.lib.units import inch
from xml.sax.saxutils import escape
from io import BytesIO


def create_pdf_report(topic, research_tasks, report):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.darkblue,
        fontSize=22,
        spaceAfter=20
    )

    heading_style = styles["Heading2"]

    body_style = styles["BodyText"]
    body_style.leading = 15
    body_style.spaceAfter = 8

    story = []

    story.append(
        Paragraph("AI RESEARCH REPORT", title_style)
    )

    story.append(
        Paragraph(
            f"<b>Research Topic:</b> {escape(topic)}",
            body_style
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph("Research Plan", heading_style)
    )

    for i, task in enumerate(research_tasks, start=1):
        story.append(
            Paragraph(
                f"{i}. {escape(task)}",
                body_style
            )
        )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph("Research Findings", heading_style)
    )

    for line in report.splitlines():

        line = line.strip()

        if not line:
            story.append(Spacer(1, 6))

        elif line.startswith("#"):
            heading = line.lstrip("#").strip()
            story.append(
                Paragraph(escape(heading), heading_style)
            )

        else:
            story.append(
                Paragraph(
                    escape(line).replace("\n", "<br/>"),
                    body_style
                )
            )

    document.build(story)

    pdf = buffer.getvalue()
    buffer.close()

    return pdf