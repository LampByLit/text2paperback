from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ParagraphKind(str, Enum):
    BODY = "body"
    HEADING = "heading"
    BLOCK_QUOTE = "block_quote"


@dataclass
class CleanupEvent:
    rule: str
    line: int | None
    detail: str
    before: str | None = None


@dataclass
class Paragraph:
    text: str
    kind: ParagraphKind = ParagraphKind.BODY


@dataclass
class ProcessResult:
    paragraphs: list[Paragraph]
    clean_text: str
    report: dict[str, Any]
    events: list[CleanupEvent] = field(default_factory=list)