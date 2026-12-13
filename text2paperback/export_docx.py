from io import BytesIO

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

from text2paperback.config import (
    BLOCK_QUOTE_INSET_INCH,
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


def _block_quote_style(doc: Document):
    try:
        style = doc.styles["Block Quote"]
    except KeyError:
        style = doc.styles.add_style("Block Quote", WD_STYLE_TYPE.PARAGRAPH)
    style.base_style = doc.styles["Normal"]
    style.font.name = _FONT
    style.font.size = Pt(_FONT_SIZE_PT)
    pf = style.paragraph_format
    inset = Inches(BLOCK_QUOTE_INSET_INCH)
    pf.left_indent = inset
    pf.right_indent = inset
    pf.first_line_indent = Inches(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return style


def _style_paragraph_font(paragraph) -> None:
    for run in paragraph.runs:
        run.font.name = _FONT
        run.font.size = Pt(_FONT_SIZE_PT)


def paragraphs_to_docx(paragraphs: list[Paragraph]) -> bytes:
    doc = Document()
    _apply_pocketbook_page(doc)

    normal = doc.styles["Normal"]
    normal.font.name = _FONT
    normal.font.size = Pt(_FONT_SIZE_PT)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    block_style = _block_quote_style(doc)

    for para in paragraphs:
        if para.kind == ParagraphKind.HEADING:
            p = doc.add_paragraph(para.text)
            p.style = doc.styles["Heading 2"]
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _style_paragraph_font(p)
            continue

        if para.kind == ParagraphKind.BLOCK_QUOTE:
            p = doc.add_paragraph(para.text, style=block_style)
            # Explicit per-paragraph indents help Google Docs honor both sides on import.
            pf = p.paragraph_format
            inset = Inches(BLOCK_QUOTE_INSET_INCH)
            pf.left_indent = inset
            pf.right_indent = inset
            pf.first_line_indent = Inches(0)
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _style_paragraph_font(p)
            continue

        p = doc.add_paragraph(para.text)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _style_paragraph_font(p)

    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()