from weather import get_json


def search_songs(term, genre="", limit=8):
    """iTunes search -> list of song dicts (empty list if nothing found).
    No API key needed. 'preview' is a 30-second clip for an audio tag."""
    query = (term + " " + genre).strip()
    data = get_json("https://itunes.apple.com/search", {
        "term": query, "media": "music", "entity": "song",
        "limit": limit, "country": "US"})
    return [{
        "id": str(s["trackId"]),
        "title": s.get("trackName"),
        "artist": s.get("artistName"),
        "genre": s.get("primaryGenreName"),
        "preview": s.get("previewUrl"),
    } for s in data.get("results", [])]
