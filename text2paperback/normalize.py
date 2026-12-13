import re
import unicodedata

from text2paperback.curly import straight_quotes_to_curly

# Space before common punctuation (PDF extraction artifact)
_SPACE_BEFORE_PUNCT = re.compile(r' +([,;:.!?)\]}"\u2019\u201d]+)')
# Stray space before closing curly quote
_SPACE_BEFORE_CLOSE_QUOTE = re.compile(r' +(\u201d)')

_QUOTE_CHARS = frozenset('"\'\u201c\u201d\u2018\u2019')
_OPEN_QUOTE = frozenset('"\u201c\u2018')
_CLOSE_QUOTE = frozenset('"\u201d\u2019')


def normalize_unicode(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


def normalize_line(line: str) -> str:
    s = normalize_unicode(line).strip()
    s = _SPACE_BEFORE_PUNCT.sub(r"\1", s)
    s = _SPACE_BEFORE_CLOSE_QUOTE.sub(r"\1", s)
    s = re.sub(r"  +", " ", s)
    return s


def fix_hyphenation_glitch(text: str) -> str:
    """Fix PDF line-break hyphens left as `re- ality` inside a paragraph."""
    if _URL.search(text):
        return text
    prev = None
    while prev != text:
        prev = text
        text = re.sub(
            r"([a-z])- ([a-z])",
            lambda m: m.group(1) + m.group(2),
            text,
        )
    return text


_URL = re.compile(r"https?://", re.I)


def normalize_paragraph(text: str) -> str:
    text = fix_hyphenation_glitch(normalize_line(text))
    return straight_quotes_to_curly(text)


def starts_with_quote(text: str) -> bool:
    t = text.lstrip()
    return bool(t) and t[0] in _OPEN_QUOTE


def looks_like_heading(text: str, cfg) -> bool:
    t = text.strip()
    if not t or len(t) > cfg.max_heading_chars:
        return False
    words = t.split()
    if len(words) > cfg.max_heading_words:
        return False
    if t.endswith((".", "?", "!", ":", ";")):
        return False
    if starts_with_quote(t):
        return False
    if re.match(r"^https?://", t, re.I):
        return False
    # Title case / single title word / ALL CAPS phrase
    alpha = re.sub(r"[^A-Za-z]", "", t)
    if not alpha:
        return False
    if alpha.isupper() and len(words) >= 1:
        return True
    if t[0].isupper() and sum(1 for w in words if w[0].isupper()) >= max(1, len(words) // 2):
        if len(words) <= 6:
            return True
    return False


def join_line_parts(parts: list[str]) -> tuple[str, list[str]]:
    """Join wrapped lines; return merged text and dehyphenation notes."""
    if not parts:
        return "", []
    notes: list[str] = []
    merged = parts[0]
    for nxt in parts[1:]:
        if merged.endswith("-") and nxt and nxt[0].islower():
            notes.append(f"dehyphen: {merged[-20:]!r} + {nxt[:20]!r}")
            merged = merged[:-1] + nxt
        else:
            merged = f"{merged} {nxt}"
    return normalize_paragraph(merged), notes