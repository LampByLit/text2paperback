import re

_PAGE_NUM = re.compile(r"^\d{1,4}$")
_LONE_PUNCT = re.compile(r"^[\.\u00b7\u2026\u2022\-–—]+$")


def is_junk_line(line: str) -> tuple[bool, str | None]:
    s = line.strip()
    if not s:
        return False, None
    if _PAGE_NUM.match(s):
        return True, "page_number"
    if _LONE_PUNCT.match(s):
        return True, "lone_punctuation"
    if s == ".":
        return True, "lone_punctuation"
    return False, None