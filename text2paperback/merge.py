from text2paperback.junk import is_junk_line
from text2paperback.models import CleanupEvent
from text2paperback.normalize import join_line_parts, normalize_line

_TERMINAL_END = frozenset('.?!"”\'')


def _sentence_complete(line: str) -> bool:
    s = line.rstrip()
    if not s:
        return True
    return s[-1] in _TERMINAL_END


def _continues_paragraph(prev_line: str, next_line: str) -> bool:
    """True when a blank run should not end the paragraph."""
    nxt = next_line.strip()
    if not nxt:
        return False
    if nxt[0].islower():
        return True
    prev = prev_line.rstrip()
    if prev.endswith("-") and nxt[0].islower():
        return True
    if not _sentence_complete(prev):
        return True
    return False


def build_paragraphs(
    raw_text: str,
    min_blank_break: int,
) -> tuple[list[str], list[CleanupEvent]]:
    lines = raw_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    events: list[CleanupEvent] = []
    content: list[tuple[int, str]] = []

    for i, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if not stripped:
            continue
        is_junk, rule = is_junk_line(stripped)
        if is_junk:
            events.append(
                CleanupEvent(rule=rule or "junk", line=i, detail="removed", before=stripped)
            )
            continue
        content.append((i, normalize_line(raw)))

    if not content:
        return [], events

    # Rebuild line stream with blank gaps between original line indices
    indexed = {lineno: text for lineno, text in content}
    line_nos = [lineno for lineno, _ in content]

    paragraphs: list[str] = []
    parts: list[str] = []

    def flush() -> None:
        nonlocal parts
        if not parts:
            return
        text, notes = join_line_parts(parts)
        if text:
            paragraphs.append(text)
            for note in notes:
                events.append(CleanupEvent(rule="dehyphenate", line=None, detail=note))
        parts = []

    # Walk original file lines for blank-run semantics
    c_idx = 0
    current_line_no = line_nos[0]
    parts.append(indexed[current_line_no])
    c_idx = 1

    while c_idx < len(line_nos):
        prev_line_no = line_nos[c_idx - 1]
        next_line_no = line_nos[c_idx]

        blank_run = 0
        for ln in range(prev_line_no + 1, next_line_no):
            if ln - 1 < len(lines) and not lines[ln - 1].strip():
                blank_run += 1

        next_text = indexed[next_line_no]
        prev_text = parts[-1]

        if blank_run >= 3:
            should_break = True
        elif blank_run == 2:
            should_break = not _continues_paragraph(prev_text, next_text)
        elif blank_run >= min_blank_break:
            should_break = True
        else:
            should_break = False

        if should_break:
            flush()
            parts.append(next_text)
        else:
            parts.append(next_text)

        c_idx += 1

    flush()
    return paragraphs, events