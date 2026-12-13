# text2paperback

Convert raw book `.txt` into cleaned text, `.docx` (with block-quote indents), and a cleanup report. Minimal web UI for [Lamp by Lit](https://lampbylit.com/magazine/).

## Local run

```powershell
cd C:\Dev\bookformatter
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

Open http://127.0.0.1:8080

## Railway

1. Push this repo to `github.com/LampByLit/text2paperback`.
2. Create a Railway service from the repo (uses `Dockerfile` / `railway.toml`).
3. Set `PORT` if required (Railway usually injects it; Dockerfile uses 8080 — override start command if needed):

   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```

Optional env:

- `MAX_UPLOAD_BYTES` — default `15728640` (15 MB)

## Output ZIP

- `{name}.docx` — body + indented block quotes (Talmud-style sections)
- `{name}.txt` — cleaned plain text
- `{name}-report.json` — machine-readable cleanup log
- `{name}-report.txt` — short human summary

## Google Docs

Set page size, EB Garamond, and line spacing in your template. Open the `.docx` in Google Docs; map paragraph indents to your “block quote” style if needed.