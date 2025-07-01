## Drake Hooks 
## Handwriting 2024

import os 
import re
import httpx
import syncedlyrics
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, Response, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from handwriting_synthesis import Hand
from spotify import router as spotify_router  # user_tokens removed

app = FastAPI()

# ✅ Session middleware with secure fallback
from datetime import timedelta

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ.get("SESSION_SECRET", "dev-secret-key"),
    max_age=900,  # 900 seconds = 15 minutes
    session_cookie="handwriting_session"
)

# ✅ Include routes and static files
app.include_router(spotify_router)
app.mount("/static", StaticFiles(directory="static"), name="static")

hand = Hand()
os.makedirs("generated", exist_ok=True)

def sanitize_text(text: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9':, ]+", "", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:80]

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    return open("static/index.html", encoding="utf-8").read()

@app.get("/auth-status")
async def auth_status(request: Request):
    return {"logged_in": bool(request.session.get("access_token"))}

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/")

@app.post("/generate-svg")
async def generate_svg(text: str = Form(...)):
    clean = sanitize_text(text)
    if not clean:
        return Response(content="", media_type="image/svg+xml")
    tmp = os.path.join("generated", "tmp.svg")
    try:
        hand.write(
            filename=tmp,
            lines=[clean],
            biases=[796],
            styles=None,
            stroke_colors=['black'],
            stroke_widths=[1],
        )
        svg = open(tmp, encoding="utf-8").read()
        return Response(content=svg, media_type="image/svg+xml")
    except ValueError:
        return Response(content="", media_type="image/svg+xml")

@app.get("/lyrics-lrc")
async def lyrics_lrc(request: Request):
    token = request.session.get("access_token")
    if not token:
        return JSONResponse([], status_code=401)

    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient() as client:
        r = await client.get(
            "https://api.spotify.com/v1/me/player/currently-playing",
            headers=headers
        )
    if r.status_code != 200:
        return JSONResponse([], status_code=r.status_code)
    item = r.json().get("item")
    if not item:
        return JSONResponse([], status_code=204)

    title  = item["name"]
    artist = item["artists"][0]["name"]

    try:
        lrc = syncedlyrics.search(f"{title} {artist}", enhanced=True)
    except:
        return JSONResponse([], status_code=500)

    word_cues = []
    for line in lrc.splitlines():
        m = re.match(r"\[(\d{2}):(\d{2})[.:](\d{2,3})\](.*)", line)
        if not m:
            continue
        mm, ss, frac, txt = m.groups()
        ms = int(mm) * 60000 + int(ss) * 1000 + int(frac.ljust(3, "0"))

        # 🔍 Remove embedded timestamps like "00:4480" or "12.345"
        txt = re.sub(r"\d{2}[:.]\d{2,4}", "", txt)

        clean = sanitize_text(txt)
        for w in clean.split():
            if not w.isdigit():  # ✅ skip numeric-only words
                word_cues.append({"time_ms": ms, "word": w})

    grouped = []
    for i in range(0, len(word_cues), 6):
        chunk = word_cues[i : i + 6]
        if not chunk:
            break
        start = chunk[0]["time_ms"]
        txt   = " ".join(wc["word"] for wc in chunk)
        grouped.append({"time_ms": start, "text": txt})

    return JSONResponse(grouped)
