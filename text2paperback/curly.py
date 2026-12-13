import re

_CURLY_OPEN = "\u201c"
_CURLY_CLOSE = "\u201d"
_CURLY_APOS = "\u2019"

_URL_CHUNK = re.compile(r"(https?://\S+)")

_OPEN_AFTER = frozenset(" \t\n\r\f([{<\u2014\u2013-")
_CLOSE_BEFORE = frozenset(" \t\n\r\f.,;:!?)>]\u201d")


def _is_straight_double(ch: str) -> bool:
    return ch == '"'


def _is_straight_single(ch: str) -> bool:
    return ch == "'"


def _curly_double_in_segment(text: str) -> str:
    if '"' not in text:
        return text
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if not _is_straight_double(ch):
            out.append(ch)
            i += 1
            continue
        prev = out[-1] if out else ""
        nxt = text[i + 1] if i + 1 < n else ""
        if not prev or prev in _OPEN_AFTER:
            out.append(_CURLY_OPEN)
        elif nxt in _CLOSE_BEFORE or not nxt:
            out.append(_CURLY_CLOSE)
        elif prev.isalnum() or prev in (_CURLY_CLOSE, ">", '"'):
            out.append(_CURLY_CLOSE)
        else:
            out.append(_CURLY_OPEN)
        i += 1
    return "".join(out)


def _curly_single_in_segment(text: str) -> str:
    if "'" not in text:
        return text
    # Contractions and possessives: word'word, word's, word'd
    text = re.sub(r"(\w)'(\w)", rf"\1{_CURLY_APOS}\2", text)
    text = re.sub(r"(\w)'s\b", rf"\1{_CURLY_APOS}s", text)
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if not _is_straight_single(ch):
            out.append(ch)
            i += 1
            continue
        prev = out[-1] if out else ""
        nxt = text[i + 1] if i + 1 < n else ""
        if not prev or prev in _OPEN_AFTER:
            out.append("\u2018")
        elif nxt in _CLOSE_BEFORE or not nxt:
            out.append(_CURLY_APOS)
        elif prev.isalnum():
            out.append(_CURLY_APOS)
        else:
            out.append("\u2018")
        i += 1
    return "".join(out)


def straight_quotes_to_curly(text: str) -> str:
    """Replace straight ' and \" with typographic quotes; leave text inside URLs unchanged."""
    if '"' not in text and "'" not in text:
        return text
    parts = _URL_CHUNK.split(text)
    converted: list[str] = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            converted.append(part)
        else:
            piece = _curly_double_in_segment(part)
            piece = _curly_single_in_segment(piece)
            converted.append(piece)
    return "".join(converted)


def count_straight_quotes(text: str) -> int:
    return text.count('"') + text.count("'")