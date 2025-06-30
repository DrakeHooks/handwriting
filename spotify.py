from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse, JSONResponse
import httpx, urllib.parse, base64

router = APIRouter()

SPOTIFY_CLIENT_ID     = "a1f2d412dc7344c69086e8d9e1d8ef8d"
SPOTIFY_CLIENT_SECRET = "fddcb41b1f584704bee7d0d990399622"
REDIRECT_URI          = "https://handwriting-873ccdfdcbaa.herokuapp.com/callback"
# we only need these two now
SCOPE = "user-read-playback-state user-read-currently-playing"

user_tokens = {}

def get_spotify_auth_url(state: str):
    params = {
        "client_id":     SPOTIFY_CLIENT_ID,
        "response_type": "code",
        "redirect_uri":  REDIRECT_URI,
        "scope":         SCOPE,
        "state":         state,
        "show_dialog":   "true",
    }
    return "https://accounts.spotify.com/authorize?" + urllib.parse.urlencode(params)

@router.get("/login")
async def login():
    return RedirectResponse(get_spotify_auth_url("static_state"))

@router.get("/callback")
async def callback(request: Request):
    if request.query_params.get("error"):
        return RedirectResponse("/")
    code = request.query_params.get("code")
    if not code:
        return RedirectResponse("/")

    token_url = "https://accounts.spotify.com/api/token"
    b64 = base64.b64encode(
        f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}".encode()
    ).decode()
    headers = {
        "Authorization": f"Basic {b64}",
        "Content-Type":  "application/x-www-form-urlencoded"
    }
    data = {
        "grant_type":   "authorization_code",
        "code":         code,
        "redirect_uri": REDIRECT_URI
    }

    async with httpx.AsyncClient() as client:
        resp = await client.post(token_url, data=data, headers=headers)

    if resp.status_code != 200:
        return RedirectResponse("/")

    tokens = resp.json()
    user_tokens["access_token"] = tokens["access_token"]
    user_tokens["refresh_token"] = tokens.get("refresh_token")
    return RedirectResponse("/")

@router.get("/current-track")
async def current_track():
    token = user_tokens.get("access_token")
    if not token:
        return JSONResponse({"error": "Not logged in"}, status_code=401)

    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            "https://api.spotify.com/v1/me/player/currently-playing",
            headers=headers
        )

    if resp.status_code == 204:
        return JSONResponse({"message": "No track playing"}, status_code=204)
    if resp.status_code != 200:
        return JSONResponse({"error": "Failed", "details": resp.json()}, status_code=resp.status_code)

    return JSONResponse(resp.json())
