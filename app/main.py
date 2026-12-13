import json
import os
import re
import zipfile
from io import BytesIO
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles

from text2paperback.pipeline import process_to_bundle

MAX_BYTES = int(os.environ.get("MAX_UPLOAD_BYTES", str(15 * 1024 * 1024)))

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="text2paperback", version="1.0.0")

if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
async def index() -> HTMLResponse:
    index_path = STATIC_DIR / "index.html"
    if not index_path.is_file():
        raise HTTPException(status_code=500, detail="UI missing")
    return HTMLResponse(index_path.read_text(encoding="utf-8"))


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


def _safe_basename(name: str | None) -> str:
    base = (name or "manuscript").rsplit(".", 1)[0]
    base = re.sub(r"[^\w\-]+", "_", base).strip("_") or "manuscript"
    return base[:80]


def _zip_bundle(base: str, docx: bytes, txt: str, report: dict) -> bytes:
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{base}.docx", docx)
        zf.writestr(f"{base}.txt", txt)
        zf.writestr(f"{base}-report.json", json.dumps(report, indent=2))
        zf.writestr(
            f"{base}-report.txt",
            _format_report_txt(report),
        )
    return buf.getvalue()


def _format_report_txt(report: dict) -> str:
    lines = ["text2paperback cleanup report", "=" * 32, ""]
    summary = report.get("summary", {})
    for k, v in summary.items():
        lines.append(f"{k}: {v}")
    lines.extend(["", "cleanup_actions:", ""])
    for k, v in report.get("cleanup_actions", {}).items():
        lines.append(f"  {k}: {v}")
    if report.get("events_truncated"):
        lines.append(f"\n(events list truncated; total_events={report.get('total_events')})")
    return "\n".join(lines) + "\n"


async def _read_input_text(file: UploadFile | None, text: str | None) -> tuple[str, str | None]:
    if file and file.filename:
        data = await file.read()
        if len(data) > MAX_BYTES:
            raise HTTPException(status_code=413, detail=f"File exceeds {MAX_BYTES} bytes")
        try:
            return data.decode("utf-8"), file.filename
        except UnicodeDecodeError as exc:
            raise HTTPException(status_code=400, detail="File must be UTF-8 text") from exc

    if text is not None and text.strip():
        encoded = text.encode("utf-8")
        if len(encoded) > MAX_BYTES:
            raise HTTPException(status_code=413, detail=f"Text exceeds {MAX_BYTES} bytes")
        return text, None

    raise HTTPException(status_code=400, detail="Provide a .txt file or paste text")


@app.post("/api/convert")
async def convert(
    file: UploadFile | None = File(default=None),
    text: str | None = Form(default=None),
) -> Response:
    raw, filename = await _read_input_text(file, text)
    base = _safe_basename(filename)

    try:
        docx_bytes, clean_txt, report = process_to_bundle(raw)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Conversion failed") from exc

    zip_bytes = _zip_bundle(base, docx_bytes, clean_txt, report)
    headers = {
        "Content-Disposition": f'attachment; filename="{base}-text2paperback.zip"',
    }
    return Response(content=zip_bytes, media_type="application/zip", headers=headers)