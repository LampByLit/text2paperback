import re

from text2paperback.config import ProcessorConfig
from text2paperback.models import Paragraph, ParagraphKind
from text2paperback.normalize import looks_like_heading, starts_with_quote

_ATTRIBUTION = re.compile(r"\s[-–—]\s+[A-Za-z]", re.I)
_OPENING_QUOTE = re.compile(r'^["\u201c\u2018\u00ab]')


def _narrow_trigger(text: str, triggers: list[str]) -> bool:
    low = text.casefold().strip()
    return any(t in low for t in triggers)


def _exits_narrow_section(text: str) -> bool:
    """Leave Talmud-style narrow mode on clear return to running prose."""
    t = text.strip()
    words = len(t.split())
    if words < 40:
        return False
    if starts_with_quote(t):
        return False
    if _ATTRIBUTION.search(t):
        return False
    if t.startswith("http"):
        return False
    return True


def _should_indent_as_block_quote(text: str, cfg: ProcessorConfig) -> bool:
    """Paragraphs that get left+right inset in the reference layout."""
    if not cfg.indent_paragraphs_starting_with_quote:
        return False
    t = text.strip()
    if not t:
        return False
    if _OPENING_QUOTE.match(t):
        return True
    return False


def classify_paragraphs(paragraphs: list[str], cfg: ProcessorConfig) -> list[Paragraph]:
    out: list[Paragraph] = []
    narrow_mode = False

    for text in paragraphs:
        if looks_like_heading(text, cfg):
            narrow_mode = False
            out.append(Paragraph(text=text, kind=ParagraphKind.HEADING))
            continue

        if _narrow_trigger(text, cfg.narrow_section_triggers):
            narrow_mode = True
            out.append(Paragraph(text=text, kind=ParagraphKind.BODY))
            continue

        if narrow_mode:
            if _exits_narrow_section(text):
                narrow_mode = False
                out.append(Paragraph(text=text, kind=ParagraphKind.BODY))
            else:
                out.append(Paragraph(text=text, kind=ParagraphKind.BLOCK_QUOTE))
            continue

        if _should_indent_as_block_quote(text, cfg):
            out.append(Paragraph(text=text, kind=ParagraphKind.BLOCK_QUOTE))
            continue

        out.append(Paragraph(text=text, kind=ParagraphKind.BODY))

    return out