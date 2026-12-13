from io import BytesIO

from docx import Document
from docx.shared import Inches

from text2paperback.config import BLOCK_QUOTE_LEFT_INCH, BLOCK_QUOTE_RIGHT_INCH
from text2paperback.models import Paragraph, ParagraphKind


def paragraphs_to_docx(paragraphs: list[Paragraph]) -> bytes:
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "EB Garamond"

    for para in paragraphs:
        if para.kind == ParagraphKind.HEADING:
            p = doc.add_paragraph(para.text)
            p.style = doc.styles["Heading 2"]
            continue
        if para.kind == ParagraphKind.BLOCK_QUOTE:
            p = doc.add_paragraph(para.text)
            pf = p.paragraph_format
            pf.left_indent = Inches(BLOCK_QUOTE_LEFT_INCH)
            pf.right_indent = Inches(BLOCK_QUOTE_RIGHT_INCH)
            continue
        doc.add_paragraph(para.text)

    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()