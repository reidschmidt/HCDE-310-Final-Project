"""'Sounds From Your Location': artists MusicBrainz connects to a place.

MusicBrainz (free, no key) records where an artist is from: their
"begin area" (where they started) and their "area" (where they're based).

Two different artists can share a name, so an artist is only shown if
iTunes has an artist with exactly that name AND the iTunes genre agrees
with the artist's MusicBrainz genre tags. (Example: a Budapest rock band
called Omega is skipped, because the iTunes "Omega" plays merengue.)
"""
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import requests

from catalog import GENRES, ITUNES_GENRE_TO_GENRE, MOODS
from music import _song, songs_by_name
from weather import get_json, normalize

# MusicBrainz asks every app to name itself, and allows 1 request a second.
# Set MUSICBRAINZ_CONTACT (an email or URL) to be a good citizen; MusicBrainz
# slows down apps it can't contact.
USER_AGENT = f"WeatherTunesStudentApp/1.1 ( {os.environ.get('MUSICBRAINZ_CONTACT') or 'student class project'} )"
_lock = threading.Lock()
_last_call = [0.0]

SKIP_TYPES = {"Orchestra", "Choir", "Character", "Other"}
SKIP_TAGS = ("audiobook", "author", "poet", "politician", "spoken word", "comedian", "actor")
NOT_MUSIC_GENRES = {"Spoken Word", "Audiobooks", "Comedy", "Podcasts", "Books"}
MAX_ARTISTS = 5
SHORTLIST = 8  # how many candidates we look up on iTunes


def _mb(path, params):
    """One MusicBrainz request, at most one per second, retried if busy."""
    for attempt in range(3):
        with _lock:
            wait = 1.1 - (time.time() - _last_call[0])
            if wait > 0:
                time.sleep(wait)
            try:
                return get_json(f"https://musicbrainz.org/ws/2/{path}", dict(params, fmt="json"),
                                headers={"User-Agent": USER_AGENT})
            except requests.HTTPError as e:
                if attempt == 2 or e.response is None or e.response.status_code != 503:
                    raise
            finally:
                _last_call[0] = time.time()
        time.sleep(1.5 * (attempt + 1))


def _quote(text):
    return '"' + text.replace("\\", " ").replace('"', " ") + '"'


def _words(text):
    return set(re.split(r"[\s/&,-]+", normalize(text))) - {"", "music", "and", "the"}


def _genre_agrees(itunes_genre, tags):
    """'Hard Rock' on iTunes vs MusicBrainz tags ['rock', 'grunge'] -> True."""
    words = _words(itunes_genre)
    key = ITUNES_GENRE_TO_GENRE.get(normalize(itunes_genre))
    if key:
        words |= _words(key)
        for alias in GENRES[key]["aliases"]:
            words |= _words(alias)
    return bool(words & {w for t in tags for w in _words(t)})


def _why(artist, place_name):
    """Plain-words reason, straight from MusicBrainz's data."""
    begin = normalize((artist.get("begin-area") or {}).get("name", ""))
    area = normalize((artist.get("area") or {}).get("name", ""))
    here = normalize(place_name)
    started = "formed" if artist.get("type") == "Group" else "started out"
    if begin == here and area == here:
        return f"MusicBrainz lists {place_name} as where they {started} and where they're based."
    if begin == here:
        return f"MusicBrainz lists {place_name} as where they {started}."
    return f"MusicBrainz lists {place_name} as their home area."


def _find_area(name, hints):
    """MusicBrainz area ID for this exact place. Many places share a name
    (Paris, France / Paris, Texas), so we pick the one whose parent area
    (county, state or country) matches what the geocoder told us."""
    data = _mb("area", {"query": f"area:{_quote(name)}", "limit": 25})
    same = [a for a in data.get("areas", []) if normalize(a["name"]) == normalize(name)]
    for hint in (normalize(h) for h in hints if h):  # most specific hint first
        for a in same:
            parents = [normalize((r.get("area") or {}).get("name", ""))
                       for group in a.get("relation-list", []) for r in group.get("relations", [])
                       if r.get("type") == "part of" and r.get("direction") == "backward"]
            if any(p and (hint in p or p in hint) for p in parents):
                return a["id"]
    return same[0]["id"] if len(same) == 1 else None


def _candidates(place_name, area_id, artists, wanted_tags):
    """Keep musicians MusicBrainz ties to this exact area; most-tagged first
    (a rough stand-in for how well known they are), with a boost for
    artists whose genres fit the mood or the user's preference."""
    out = []
    for a in artists:
        begin, area = a.get("begin-area") or {}, a.get("area") or {}
        if area_id:
            here = area_id in (begin.get("id"), area.get("id"))
        else:
            here = normalize(place_name) in (normalize(begin.get("name", "")), normalize(area.get("name", "")))
        if not here or a.get("type") in SKIP_TYPES:
            continue
        tags = [t["name"] for t in sorted(a.get("tags", []), key=lambda t: -t.get("count", 0))]
        if not tags or any(s in t for t in tags for s in SKIP_TAGS):
            continue  # untagged artists can't be checked against iTunes
        fits = [t for t in tags if any(w in t or t in w for w in wanted_tags)]
        score = sum(t.get("count", 0) for t in a.get("tags", [])) + (15 if fits else 0)
        out.append({"mb": a, "tags": tags, "fits": bool(fits), "score": score})
    out.sort(key=lambda c: -c["score"])
    return out


def _artists_from(name, hints, wanted, allow_name_only):
    """Candidates from one place. Without a confirmed area, only fall back
    to matching by name when the place is the best-known one with that name."""
    try:
        area_id = _find_area(name, hints)
    except requests.RequestException:
        area_id = None
    if not area_id and not allow_name_only:
        return []
    q = f"beginarea:{_quote(name)} OR area:{_quote(name)}"
    return _candidates(name, area_id, _mb("artist", {"query": q, "limit": 100}).get("artists", []), wanted)


def find_local_artists(place, mood_key, genre_key=None):
    """-> {"place": "Tacoma", "widened": bool, "artists": [...]}."""
    city, region, country = place["name"], place.get("region", ""), place.get("country", "")
    wanted = list(MOODS.get(mood_key, {}).get("tags", []))
    if genre_key in GENRES:
        wanted = [genre_key, *[normalize(a) for a in GENRES[genre_key]["aliases"]]] + wanted

    pool = _artists_from(city, [place.get("county"), region, country], wanted, place.get("is_primary"))
    label = city
    if not pool and region and normalize(region) != normalize(city):
        # Small town: widen to artists MusicBrainz places in the state/region
        try:
            wider = _artists_from(region, [country], wanted, False)
        except requests.RequestException:
            wider = []
        if len(wider) > len(pool):
            pool, label = wider, region
    shortlist = pool[:SHORTLIST]

    # Same name on iTunes, kept only if the iTunes genre agrees with the
    # artist's MusicBrainz tags (so a namesake in another genre is skipped)
    with ThreadPoolExecutor(max_workers=4) as ex:
        futures = [ex.submit(songs_by_name, c["mb"]["name"], 10) for c in shortlist]
        for c, f in zip(shortlist, futures):
            try:
                tracks = f.result()
            except Exception:
                continue
            c["tracks"] = [t for t in tracks if _genre_agrees(t.get("primaryGenreName", ""), c["tags"])]

    picked = []
    for c in shortlist:
        tracks = [t for t in c.get("tracks", []) if t.get("primaryGenreName") not in NOT_MUSIC_GENRES]
        if tracks and len(picked) < MAX_ARTISTS:
            a = c["mb"]
            picked.append({
                "name": a["name"],
                "why": _why(a, label),
                "tags": c["tags"][:3],
                "fits": c["fits"],
                "musicbrainz_url": f"https://musicbrainz.org/artist/{a['id']}",
                "songs": [_song(t, "Local artist", a["name"]) for t in tracks[:2]],
            })
    picked.sort(key=lambda p: not p["fits"])  # mood/genre fits first
    return {"place": label, "widened": label != city, "artists": picked}
