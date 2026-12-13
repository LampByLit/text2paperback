import zipfile
from io import BytesIO

from text2paperback.export_docx import paragraphs_to_docx
from text2paperback.models import Paragraph, ParagraphKind

p = Paragraph("“Test quote with both sides indented.” - Author", ParagraphKind.BLOCK_QUOTE)
data = paragraphs_to_docx([p])
with zipfile.ZipFile(BytesIO(data)) as zf:
    xml = zf.read("word/document.xml").decode("utf-8")
    if "w:right=" in xml or 'w:right="' in xml:
        print("right indent present in xml")
    else:
        print("NO right indent in xml")
    idx = xml.find("Test quote")
    print(xml[idx - 200 : idx + 80])