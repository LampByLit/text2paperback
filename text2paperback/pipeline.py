import re
from collections import Counter
from typing import Any

from text2paperback.config import DEFAULT_CONFIG, ProcessorConfig
from text2paperback.export_docx import paragraphs_to_docx
from text2paperback.merge import build_paragraphs
from text2paperback.models import CleanupEvent, ParagraphKind, ProcessResult
from text2paperback.curly import count_straight_quotes
from text2paperback.normalize import normalize_unicode
from text2paperback.quotes import classify_paragraphs


def process_text(raw: str, cfg: ProcessorConfig | None = None) -> ProcessResult:
    cfg = cfg or DEFAULT_CONFIG
    raw = normalize_unicode(raw)
    events: list[CleanupEvent] = []

    paragraph_texts, merge_events = build_paragraphs(
        raw, min_blank_break=cfg.min_blank_lines_paragraph_break
    )
    events.extend(merge_events)

    paragraphs = classify_paragraphs(paragraph_texts, cfg)
    clean_lines = [p.text for p in paragraphs]
    clean_text = "\n\n".join(clean_lines)

    counts = Counter(p.kind.value for p in paragraphs)
    rule_counts = Counter(e.rule for e in events)

    hyphen_glitch = len(re.findall(r"[a-z]- [a-z]", clean_text))
    straight_quotes_remaining = count_straight_quotes(clean_text)

    report: dict[str, Any] = {
        "summary": {
            "input_characters": len(raw),
            "paragraphs": len(paragraphs),
            "body_paragraphs": counts.get(ParagraphKind.BODY.value, 0),
            "block_quote_paragraphs": counts.get(ParagraphKind.BLOCK_QUOTE.value, 0),
            "heading_paragraphs": counts.get(ParagraphKind.HEADING.value, 0),
            "remaining_hyphen_glitch_count": hyphen_glitch,
            "straight_quotes_remaining": straight_quotes_remaining,
        },
        "cleanup_actions": dict(rule_counts),
        "events": [
            {
                "rule": e.rule,
                "line": e.line,
                "detail": e.detail,
                "before": e.before,
            }
            for e in events[:500]
        ],
        "events_truncated": len(events) > 500,
        "total_events": len(events),
    }

    return ProcessResult(
        paragraphs=paragraphs,
        clean_text=clean_text,
        report=report,
        events=events,
    )


def process_to_bundle(raw: str, cfg: ProcessorConfig | None = None) -> tuple[bytes, str, dict]:
    """Return (docx_bytes, clean_txt, report_dict)."""
    result = process_text(raw, cfg)
    docx = paragraphs_to_docx(result.paragraphs)
    return docx, result.clean_text, result.report