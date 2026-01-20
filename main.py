from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import RedirectResponse
import json
import os
from datetime import datetime

app = FastAPI()

# CORS for frontend testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load mock database
with open(os.path.join(os.path.dirname(__file__), "mock_db.json"), encoding="utf-8") as f:
    MOCK_DB = json.load(f)

AUDIT_LOG = os.path.join(os.path.dirname(__file__), "audit.log")

LANGUAGES = ["en", "es", "de", "fr"]

SUPPORT_EMAIL = "support@medical-ifu.com"


def log_audit(event: dict):
    event["timestamp"] = datetime.utcnow().isoformat()
    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")


def get_language(request: Request):
    lang = request.query_params.get("lang")
    if lang and lang in LANGUAGES:
        return lang
    accept = request.headers.get("accept-language", "en").split(",")[0]
    return accept if accept in LANGUAGES else "en"


def get_ifu(gtin, serial, lang):
    # Simulate lookup
    for entry in MOCK_DB["ifus"]:
        if entry["gtin"] == gtin and (entry["serial"] == serial or entry["serial"] == "*"):
            if lang in entry["languages"]:
                return entry
    return None


def get_notice(gtin, serial):
    for notice in MOCK_DB["notices"]:
        if notice["gtin"] == gtin and (notice["serial"] == serial or notice["serial"] == "*"):
            return notice["message"]
    return None


@app.get("/ifu/01/{gtin}/21/{serial}")
async def serve_ifu(gtin: str, serial: str, request: Request):
    lang = get_language(request)
    event = {"gtin": gtin, "serial": serial, "lang": lang, "ip": request.client.host}
    ifu = get_ifu(gtin, serial, lang)
    notice = get_notice(gtin, serial)
    if ifu:
        file_path = os.path.join(os.path.dirname(__file__), "ifus", lang, ifu["file"])
        if os.path.exists(file_path):
            log_audit({**event, "result": "success", "file": file_path})
            html = f"""
            <html><body>
            <h2>Instructions for Use ({lang.upper()})</h2>
            {f'<div style=\'color:red\'>{notice}</div>' if notice else ''}
            <a href='/download/{lang}/{ifu['file']}'>Download PDF</a>
            </body></html>"""
            return HTMLResponse(content=html)
        else:
            log_audit({**event, "result": "file_not_found"})
            raise HTTPException(status_code=404, detail="IFU file not found.")
    else:
        log_audit({**event, "result": "not_found"})
        return HTMLResponse(content=f"""
        <html><body>
        <h2>IFU Not Found or Expired</h2>
        <p>The code you scanned is invalid or expired.<br>
        Please contact <a href='mailto:{SUPPORT_EMAIL}'>{SUPPORT_EMAIL}</a> for assistance.</p>
        </body></html>""", status_code=404)


@app.get("/download/{lang}/{filename}")
async def download_ifu(lang: str, filename: str):
    file_path = os.path.join(os.path.dirname(__file__), "ifus", lang, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="application/pdf", filename=filename)
    else:
        return JSONResponse({"error": "File not found."}, status_code=404)


@app.get("/")
async def root():
    return RedirectResponse(url="/ifu/01/01234567890123/21/ABC123")



