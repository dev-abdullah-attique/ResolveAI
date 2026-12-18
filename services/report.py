from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape

def make_pdf(filename, result):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph("ResolveAI Document Intelligence Report", styles["Title"]),
             Paragraph(escape(filename), styles["Heading2"]),
             Paragraph("Prototype only — not legal advice.", styles["Italic"]),
             Spacer(1, 12)]
    def add_section(title, body):
        story.append(Paragraph(escape(title), styles["Heading2"]))
        story.append(Paragraph(escape(str(body)), styles["BodyText"]))
        story.append(Spacer(1, 8))
    analysis = result.get("analysis", {})
    add_section("Classification", result.get("classification", {}))
    add_section("Summary", analysis.get("summary", {}))
    add_section("Key details", analysis.get("key_details", {}))
    add_section("Clauses", analysis.get("clauses", []))
    add_section("Obligations", analysis.get("obligations", []))
    add_section("Deadlines", analysis.get("deadlines", []))
    add_section("Potential issues", analysis.get("risks", []))
    add_section("Verification", result.get("verification", {}))
    add_section("Action plan", result.get("action_plan", {}))
    doc.build(story)
    return buffer.getvalue()
