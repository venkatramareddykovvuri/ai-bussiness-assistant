from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_CENTER
from xml.sax.saxutils import escape


def create_resume(data, filename):

    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=20*mm,
        leftMargin=20*mm,
        topMargin=18*mm,
        bottomMargin=18*mm
    )

    styles = getSampleStyleSheet()

    name_style = ParagraphStyle(
        "Name",
        parent=styles["Title"],
        fontSize=23,
        textColor=colors.HexColor("#123B65"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    heading_style = ParagraphStyle(
        "Heading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#0877B9"),
        fontSize=13,
        spaceBefore=14,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=10,
        leading=16,
        spaceAfter=5
    )

    story = []

    story.append(Paragraph(escape(data["name"]), name_style))

    contact = escape(data["email"]) + " | " + escape(data["phone"])
    story.append(Paragraph(contact, body_style))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#0877B9")))

    story.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
    story.append(Paragraph(
        escape(data["ai_content"]).replace("\n", "<br/>"),
        body_style
    ))

    sections = [
        ("EDUCATION", "education"),
        ("TECHNICAL SKILLS", "skills"),
        ("PROJECTS", "projects")
    ]

    for title, key in sections:
        story.append(Paragraph(title, heading_style))
        text = escape(data[key]).replace("\n", "<br/>")
        story.append(Paragraph(text, body_style))

    doc.build(story)