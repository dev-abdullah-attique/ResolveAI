from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


NAVY = colors.HexColor("#10243e")
BLUE = colors.HexColor("#1f6feb")
MUTED = colors.HexColor("#52677f")
PALE_BLUE = colors.HexColor("#eef4ff")
GRID = colors.HexColor("#dce4ef")


def _label(key):
    return str(key).replace("_", " ").strip().capitalize()


def _plain(value):
    if value is None or value == "":
        return "Not provided"
    if isinstance(value, dict):
        parts = [
            f"{_label(key)}: {_plain(item)}"
            for key, item in value.items()
            if item is not None and item != ""
        ]
        return "; ".join(parts) or "Not provided"
    if isinstance(value, (list, tuple)):
        parts = [_plain(item) for item in value if item is not None and item != ""]
        return "; ".join(parts) or "Not provided"
    return str(value)


def _paragraph(value, style):
    text = escape(_plain(value)).replace("\r\n", "\n").replace("\n", "<br/>")
    return Paragraph(text, style)


def _styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportBrand",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        textColor=BLUE,
        spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=29,
        alignment=TA_LEFT,
        textColor=NAVY,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name="ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=MUTED,
        spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        name="ReportSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=19,
        textColor=NAVY,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        name="ReportSubheading",
        parent=styles["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        textColor=NAVY,
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        name="ReportBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=NAVY,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name="ReportSmall",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8,
        leading=11,
        textColor=MUTED,
    ))
    styles.add(ParagraphStyle(
        name="ReportTableHeader",
        parent=styles["BodyText"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.white,
    ))
    return styles


def _section(story, title, styles):
    story.append(Paragraph(escape(title), styles["ReportSection"]))
    story.append(HRFlowable(
        width="100%", thickness=1, color=GRID, spaceBefore=0, spaceAfter=7
    ))


def _key_value_table(data, styles, width):
    if not isinstance(data, dict) or not data:
        return [_paragraph("No details were provided.", styles["ReportBody"])]
    rows = []
    for key, value in data.items():
        rows.append([
            _paragraph(_label(key), styles["ReportSubheading"]),
            _paragraph(value, styles["ReportBody"]),
        ])
    table = Table(rows, colWidths=[width * 0.28, width * 0.72], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), PALE_BLUE),
        ("GRID", (0, 0), (-1, -1), 0.4, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return [table]


def _data_table(items, columns, styles, widths):
    if not items:
        return []
    rows = [[
        Paragraph(escape(label), styles["ReportTableHeader"])
        for label, _ in columns
    ]]
    for item in items:
        record = item if isinstance(item, dict) else {}
        rows.append([
            _paragraph(record.get(key), styles["ReportBody"])
            for _, key in columns
        ])
    table = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE_BLUE]),
        ("GRID", (0, 0), (-1, -1), 0.4, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return [table]


def _detail_items(items, fields, styles, empty_text):
    if not items:
        return [_paragraph(empty_text, styles["ReportBody"])]
    story = []
    for index, item in enumerate(items, 1):
        record = item if isinstance(item, dict) else {"details": item}
        title = record.get("title") or record.get("event") or record.get("party")
        if not title:
            title = f"Item {index}"
        story.append(Paragraph(escape(_plain(title)), styles["ReportSubheading"]))
        for label, key in fields:
            value = record.get(key)
            if value is None or value == "" or value == []:
                continue
            story.append(Paragraph(
                f"<b>{escape(label)}:</b> {escape(_plain(value))}",
                styles["ReportBody"],
            ))
        story.append(Spacer(1, 3))
    return story


def _bullet_items(items, styles, empty_text):
    if not items:
        return [_paragraph(empty_text, styles["ReportBody"])]
    return [
        Paragraph(
            escape(_plain(item)).replace("\n", "<br/>"),
            styles["ReportBody"],
            bulletText="-",
        )
        for item in items
    ]


def _draw_page(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.6)
    canvas.line(doc.leftMargin, 14 * mm, A4[0] - doc.rightMargin, 14 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(
        doc.leftMargin, 9 * mm, "ResolveAI | Prototype only — not legal advice"
    )
    canvas.drawRightString(A4[0] - doc.rightMargin, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def make_pdf(filename, result):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=17 * mm,
        bottomMargin=20 * mm,
        title="ResolveAI Document Intelligence Report",
        author="ResolveAI",
    )
    styles = _styles()
    width = A4[0] - doc.leftMargin - doc.rightMargin
    analysis = result.get("analysis") or {}
    classification = result.get("classification") or {}
    verification = result.get("verification") or {}
    action_plan = result.get("action_plan") or {}
    story = [
        Paragraph("RESOLVEAI", styles["ReportBrand"]),
        Paragraph("Document intelligence report", styles["ReportTitle"]),
        Paragraph(escape(_plain(filename)), styles["ReportSubtitle"]),
        Paragraph(
            "Prototype only — informational, not legal advice. "
            "Review important decisions with a qualified professional.",
            styles["ReportSmall"],
        ),
        Spacer(1, 9),
        HRFlowable(width="100%", thickness=2, color=BLUE, spaceAfter=5),
    ]

    _section(story, "Classification", styles)
    story.extend(_key_value_table(classification, styles, width))

    _section(story, "Summary", styles)
    summary = analysis.get("summary", result.get("summary", {}))
    if isinstance(summary, dict):
        summary = summary.get("plain_language_summary", summary)
    story.append(_paragraph(summary, styles["ReportBody"]))

    _section(story, "Key details", styles)
    story.extend(_key_value_table(
        analysis.get("key_details", result.get("key_details", {})), styles, width
    ))

    _section(story, "Clauses", styles)
    story.extend(_detail_items(
        analysis.get("clauses", result.get("clauses", [])),
        [
            ("Plain-language explanation", "plain_language"),
            ("Location", "page_or_section"),
            ("Evidence", "evidence"),
        ],
        styles,
        "No clauses were identified.",
    ))

    _section(story, "Obligations", styles)
    obligations = analysis.get("obligations", result.get("obligations", []))
    if obligations:
        story.extend(_data_table(
            obligations,
            [("Responsible party", "party"), ("Obligation", "obligation"),
             ("When", "when"), ("Evidence", "evidence")],
            styles,
            [width * 0.19, width * 0.35, width * 0.16, width * 0.30],
        ))
    else:
        story.append(_paragraph("No obligations were identified.", styles["ReportBody"]))

    _section(story, "Deadlines", styles)
    deadlines = analysis.get("deadlines", result.get("deadlines", []))
    if deadlines:
        story.extend(_data_table(
            deadlines,
            [("Event", "event"), ("Date or trigger", "date_or_trigger"),
             ("Certainty", "certainty"), ("Evidence", "evidence")],
            styles,
            [width * 0.22, width * 0.28, width * 0.16, width * 0.34],
        ))
    else:
        story.append(_paragraph("No deadlines were identified.", styles["ReportBody"]))

    _section(story, "Potential issues", styles)
    story.extend(_detail_items(
        analysis.get("risks", result.get("risks", [])),
        [
            ("Severity", "severity"),
            ("Explanation", "explanation"),
            ("Evidence", "evidence"),
            ("Question for a lawyer", "question_for_lawyer"),
        ],
        styles,
        "No potential issues were identified.",
    ))

    _section(story, "Verification", styles)
    if isinstance(verification, dict):
        status = verification.get("overall_status")
        if status:
            story.append(Paragraph(
                f"<b>Overall status:</b> {escape(_plain(status))}",
                styles["ReportBody"],
            ))
        for key, title in (
            ("unsupported_claims", "Unsupported claims"),
            ("missing_caveats", "Missing caveats"),
            ("corrections", "Corrections"),
        ):
            items = verification.get(key, [])
            if items:
                story.append(Paragraph(escape(title), styles["ReportSubheading"]))
                story.extend(_bullet_items(items, styles, "None."))
    story.append(_paragraph(
        "This is an automated consistency check, not legal validation.",
        styles["ReportSmall"],
    ))

    _section(story, "Action plan", styles)
    checklist = result.get("action_checklist") or action_plan.get("checklist", [])
    story.append(Paragraph("Next steps", styles["ReportSubheading"]))
    story.extend(_bullet_items(checklist, styles, "No action items were identified."))
    for key, title in (
        ("questions_for_professional", "Questions for a professional"),
        ("missing_information", "Information still needed"),
    ):
        items = action_plan.get(key, [])
        if items:
            story.append(Paragraph(escape(title), styles["ReportSubheading"]))
            story.extend(_bullet_items(items, styles, "None listed."))

    doc.build(story, onFirstPage=_draw_page, onLaterPages=_draw_page)
    return buffer.getvalue()
