from pypdf import PdfReader
from docx import Document
from io import BytesIO

def extract_text(uploaded_file):
    data = uploaded_file.getvalue()
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        pages = []
        for i, page in enumerate(reader.pages, 1):
            pages.append(f"[Page {i}]\n" + (page.extract_text() or ""))
        return "\n\n".join(pages)
    if name.endswith(".docx"):
        doc = Document(BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    raise ValueError("Only PDF and DOCX are supported")
