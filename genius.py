import requests
from bs4 import BeautifulSoup

GENIUS_API_TOKEN = "Aqe2JxFyRf-YPkIvLNCtwUIk35ctP-yKopioPhVFstTcv_zEKRUR_HqvJ96zams1"

def search_genius(song_title, artist_name=None):
    headers = {
        "Authorization": f"Bearer {GENIUS_API_TOKEN}"
    }

    query = song_title
    if artist_name:
        query += f" {artist_name}"

    response = requests.get(
        f"https://api.genius.com/search?q={requests.utils.quote(query)}",
        headers=headers
    )

    if response.status_code != 200:
        return None

    hits = response.json()["response"]["hits"]
    if not hits:
        return None

    song_url = hits[0]["result"]["url"]
    return song_url


def scrape_lyrics_from_genius(url):
    response = requests.get(url)
    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    lyrics_divs = soup.select("div[data-lyrics-container=true]")

    lyrics = "\n".join([div.get_text(separator="\n") for div in lyrics_divs])
    return lyrics.strip()


def get_song_lyrics(song_title, artist_name=None):
    song_url = search_genius(song_title, artist_name)
    if not song_url:
        return "Lyrics not found."

    lyrics = scrape_lyrics_from_genius(song_url)
    return lyrics or "Lyrics could not be scraped."
