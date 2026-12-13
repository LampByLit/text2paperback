from dataclasses import dataclass, field

# Pocketbook trim (inches)
PAGE_WIDTH_INCH = 4.25
PAGE_HEIGHT_INCH = 6.87
PAGE_MARGIN_INCH = 0.6

# Reference PDF: quote text block ~318pt wide vs body ~430pt
_BODY_TEXT_WIDTH_PT = 430.0
_QUOTE_TEXT_WIDTH_PT = 318.0
_CONTENT_WIDTH_INCH = PAGE_WIDTH_INCH - (2 * PAGE_MARGIN_INCH)
_QUOTE_WIDTH_INCH = _CONTENT_WIDTH_INCH * (_QUOTE_TEXT_WIDTH_PT / _BODY_TEXT_WIDTH_PT)
BLOCK_QUOTE_INSET_INCH = max((_CONTENT_WIDTH_INCH - _QUOTE_WIDTH_INCH) / 2, 0.35)

# Legacy aliases
BLOCK_QUOTE_LEFT_INCH = BLOCK_QUOTE_INSET_INCH
BLOCK_QUOTE_RIGHT_INCH = BLOCK_QUOTE_INSET_INCH


@dataclass
class ProcessorConfig:
    """Tunable rules for cleanup and quote detection."""

    narrow_section_triggers: list[str] = field(
        default_factory=lambda: [
            "from the talmud",
        ]
    )
    min_blank_lines_paragraph_break: int = 2
    max_heading_words: int = 10
    max_heading_chars: int = 72
    indent_paragraphs_starting_with_quote: bool = True


DEFAULT_CONFIG = ProcessorConfig()