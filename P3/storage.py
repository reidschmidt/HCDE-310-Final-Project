import json
import uuid
from pathlib import Path

FILE = Path(__file__).resolve().parent / "playlists.json"


def load_playlists():
    """Read the file; start with an empty list if it isn't there yet."""
    if not FILE.exists():
        return []
    try:
        return json.loads(FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []  # damaged file: don't crash the app


def save_playlist(name, weather, mood, songs):
    """load -> change -> save."""
    playlists = load_playlists()
    playlists.append({
        "playlist_id": uuid.uuid4().hex[:8],
        "name": name,
        "weather_condition": weather["condition"],
        "city": weather["city"],
        "mood": mood,
        "songs": songs,
    })
    FILE.write_text(json.dumps(playlists, indent=2), encoding="utf-8")


def delete_playlist(playlist_id):
    playlists = [p for p in load_playlists() if p["playlist_id"] != playlist_id]
    FILE.write_text(json.dumps(playlists, indent=2), encoding="utf-8")
