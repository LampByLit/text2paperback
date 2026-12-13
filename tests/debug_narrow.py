from text2paperback.config import DEFAULT_CONFIG
from text2paperback.pipeline import process_text

PATH = r"C:\Users\garag\OneDrive\Documents\books\TRH77\TRH77.txt"


def main() -> None:
    r = process_text(open(PATH, encoding="utf-8").read())
    narrow = False
    for p in r.paragraphs:
        if "from the talmud" in p.text.casefold():
            narrow = True
            print("TRIGGER", p.text)
            continue
        if not narrow:
            continue
        from text2paperback.quotes import _exits_narrow_section

        ex = _exits_narrow_section(p.text)
        print("EX", ex, p.kind.value, p.text[:90].replace("\n", " "))
        if ex:
            break


if __name__ == "__main__":
    main()