from dataclasses import dataclass, field

# Pocketbook trim (inches)
PAGE_WIDTH_INCH = 4.25
PAGE_HEIGHT_INCH = 6.87
PAGE_MARGIN_INCH = 0.6

# PDF-derived block-quote indents: ~57pt each side at 72pt/in
BLOCK_QUOTE_LEFT_INCH = 0.79
BLOCK_QUOTE_RIGHT_INCH = 0.75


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


DEFAULT_CONFIG = ProcessorConfig()