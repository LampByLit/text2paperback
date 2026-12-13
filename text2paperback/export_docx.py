from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

from text2paperback.config import (
    BLOCK_QUOTE_LEFT_INCH,
    BLOCK_QUOTE_RIGHT_INCH,
    PAGE_HEIGHT_INCH,
    PAGE_MARGIN_INCH,
    PAGE_WIDTH_INCH,
)
from text2paperback.models import Paragraph, ParagraphKind

_FONT = "EB Garamond"
_FONT_SIZE_PT = 11


def _apply_pocketbook_page(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(PAGE_WIDTH_INCH)
    section.page_height = Inches(PAGE_HEIGHT_INCH)
    margin = Inches(PAGE_MARGIN_INCH)
    section.left_margin = margin
    section.right_margin = margin
    section.top_margin = margin
    section.bottom_margin = margin


def _style_paragraph_font(paragraph) -> None:
    for run in paragraph.runs:
        run.font.name = _FONT
        run.font.size = Pt(_FONT_SIZE_PT)


def _justify(paragraph) -> None:
    paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def paragraphs_to_docx(paragraphs: list[Paragraph]) -> bytes:
    doc = Document()
    _apply_pocketbook_page(doc)

    normal = doc.styles["Normal"]
    normal.font.name = _FONT
    normal.font.size = Pt(_FONT_SIZE_PT)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for para in paragraphs:
        if para.kind == ParagraphKind.HEADING:
            p = doc.add_paragraph(para.text)
            p.style = doc.styles["Heading 2"]
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _style_paragraph_font(p)
            continue

        if para.kind == ParagraphKind.BLOCK_QUOTE:
            p = doc.add_paragraph(para.text)
            pf = p.paragraph_format
            pf.left_indent = Inches(BLOCK_QUOTE_LEFT_INCH)
            pf.right_indent = Inches(BLOCK_QUOTE_RIGHT_INCH)
            _justify(p)
            _style_paragraph_font(p)
            continue

        p = doc.add_paragraph(para.text)
        _justify(p)
        _style_paragraph_font(p)

    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()