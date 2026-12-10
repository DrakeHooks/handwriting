"""Public handwriting demo, intentionally independent of Spotify and Heroku."""
import asyncio
import re
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import parse_qs

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from handwriting_synthesis import Hand, drawing

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
DEMO = ROOT / "portfolio.html"
MAX_BODY = 2048
MAX_TEXT = 80

@asynccontextmanager
async def lifespan(app):
    model = await run_in_threadpool(Hand)
    await run_in_threadpool(draw_svg, model, 'Ready')
    app.state.model = model
    app.state.render_lock = asyncio.Lock()
    yield

app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=STATIC), name="static")

@app.middleware("http")
async def response_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
        "object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
    )
    if request.url.path == "/generate-svg":
        response.headers["Cache-Control"] = "no-store"
    return response

@app.get("/")
async def index():
    return FileResponse(DEMO if DEMO.is_file() else STATIC / "index.html", media_type="text/html")

@app.get("/healthz")
async def health():
    return {"status": "ready"}

@app.get("/auth-status")
async def auth_status():
    return {"logged_in": False, "spotify_enabled": False}

def draw_svg(model, text):
    with tempfile.TemporaryDirectory(prefix="handwriting-") as directory:
        target = Path(directory) / "drawing.svg"
        model.write(filename=str(target), lines=[text], biases=[796],
                    styles=None, stroke_colors=["black"], stroke_widths=[1])
        return target.read_bytes()

@app.post("/generate-svg")
async def generate_svg(request: Request):
    if request.headers.get("sec-fetch-site") == "cross-site":
        return JSONResponse({"error": "Use the demo page to submit text."}, 403)
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/x-www-form-urlencoded":
        return JSONResponse({"error": "Expected a URL-encoded form."}, 415)
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > MAX_BODY:
            return JSONResponse({"error": "Input is too long."}, 413)
        data.extend(chunk)
    try:
        text = parse_qs(data.decode("utf-8"), max_num_fields=4).get("text", [""])[0]
    except (UnicodeDecodeError, ValueError):
        return JSONResponse({"error": "Invalid input."}, 400)
    clean = re.sub(r"[^A-Za-z0-9':, ]+", "", text)
    supported = set(drawing.alphabet)
    clean = "".join(char if char in supported else char.lower() for char in clean)
    clean = " ".join(clean.split())[:MAX_TEXT]
    if not clean:
        return Response(status_code=204)
    lock = app.state.render_lock
    if lock.locked():
        return JSONResponse({"error": "Rendering another request. Please retry."}, 503,
                            headers={"Retry-After": "1"})
    async with lock:
        try:
            svg = await run_in_threadpool(draw_svg, app.state.model, clean)
        except ValueError:
            return JSONResponse({"error": "Could not render that input."}, 422)
    return Response(svg, media_type="image/svg+xml")
