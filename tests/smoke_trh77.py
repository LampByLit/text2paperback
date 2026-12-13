from text2paperback.models import ParagraphKind
from text2paperback.pipeline import process_text

PATH = r"C:\Users\garag\OneDrive\Documents\books\TRH77\TRH77.txt"


def main() -> None:
    raw = open(PATH, encoding="utf-8").read()
    r = process_text(raw)
    bq = [p for p in r.paragraphs if p.kind == ParagraphKind.BLOCK_QUOTE]
    print("block_quotes", len(bq))
    for p in bq[:3]:
        print(" ", p.text[:72])
    assert "However, in Judaism" in r.clean_text
    assert r.report["cleanup_actions"].get("page_number", 0) >= 200
    assert len(bq) > 50


if __name__ == "__main__":
    main()