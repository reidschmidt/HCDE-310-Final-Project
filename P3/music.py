"""Finds songs on iTunes (no API key needed).

How a playlist is built:
1. Work out what the user's music box means: a genre we know (grunge),
   an artist on iTunes (J. Cole, Peso Pluma), or a genre name iTunes uses.
2. Look up songs BY those artists, and keep only tracks whose artist
   really is that artist (no title-word matches, karaoke or covers).
3. The weather mood only decides *which* artists inside the genre we lean
   on (calmer or more energetic). It never replaces the user's choice.
If the box is empty, the weather mood picks the artists by itself.
"""
import difflib
import math
import random
import re
from concurrent.futures import ThreadPoolExecutor

import requests

from catalog import GENRES, ITUNES_GENRE_TO_GENRE
from weather import get_json, normalize

PLAYLIST_SIZE = 10
JUNK_WORDS = ("karaoke", "tribute", "made famous", "in the style of", "originally performed",
              "lullaby", "music box", "8-bit", "piano tribute", "workout remix")
VARIANT = re.compile(r"\b(live|remix|instrumental|demo|sped up|slowed|a ?cappella|remastered live)\b")
ARTIST_SPLIT = re.compile(r"\s*(?:,|&|\bfeat\.?|\bft\.?|\bwith\b|\bx\b|/)\s*", re.I)


class MusicServiceBusy(Exception):
    """iTunes is refusing requests for a bit (it allows ~20 a minute)."""


def _itunes(path, params):
    try:
        return get_json(f"https://itunes.apple.com/{path}", dict(params, country="US"))
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code in (403, 429):
            raise MusicServiceBusy() from e
        raise


def _key(name):
    """Compact form for comparing names: 'J. Cole' and 'j cole' -> 'jcole'."""
    n = normalize(name).replace("&", " and ")
    return "".join(c for c in n if c.isalnum())


def _is_by(track_artist, target):
    """True if 'Bon Iver' or 'Bon Iver & Taylor Swift' is by target 'Bon Iver'."""
    t = _key(target)
    return _key(track_artist) == t or any(_key(p) == t for p in ARTIST_SPLIT.split(track_artist) if p)


def _title_key(title):
    t = re.sub(r"[\(\[].*?[\)\]]", "", normalize(title)).split(" - ")[0]
    return "".join(c for c in t if c.isalnum())


def _clean(tracks):
    """Drop karaoke/tribute tracks and repeats; put live/remix versions last."""
    seen, good, variants = set(), [], []
    for t in tracks:
        if t.get("wrapperType") != "track" or t.get("kind") != "song":
            continue
        text = normalize(" ".join([t.get("trackName", ""), t.get("collectionName", ""), t.get("artistName", "")]))
        if any(w in text for w in JUNK_WORDS):
            continue
        k = _title_key(t.get("trackName", ""))
        if not k or k in seen:
            continue
        seen.add(k)
        (variants if VARIANT.search(normalize(t.get("trackName", ""))) else good).append(t)
    return good + variants


def _song(t, reason, lead=None):
    art = t.get("artworkUrl100") or ""
    return {
        "id": str(t["trackId"]),
        "title": t.get("trackName"),
        "artist": t.get("artistName"),
        "genre": t.get("primaryGenreName"),
        "preview": t.get("previewUrl"),
        "artwork": art.replace("100x100bb", "300x300bb"),
        "url": t.get("trackViewUrl"),
        "reason": reason,
        "lead": lead or t.get("artistName"),  # main artist, for "More like this"
    }


def _pick(tracks, n, top=8):
    """A few of an artist's most popular songs (iTunes lists them first),
    randomly chosen so 'shuffle' gives a different playlist."""
    pool = tracks[:max(top, n)]
    return random.sample(pool, min(n, len(pool)))


def _spread(songs):
    """Reorder so the same artist doesn't play twice in a row."""
    groups = {}
    for s in songs:
        groups.setdefault(s["artist"], []).append(s)
    out = []
    while any(groups.values()):
        for g in groups.values():
            if g:
                out.append(g.pop(0))
    return out


# ---------- talking to iTunes ----------

def songs_by_name(artist, limit=30):
    """Songs whose artist is exactly `artist` (popular ones first)."""
    data = _itunes("search", {"term": artist, "attribute": "artistTerm", "entity": "song", "limit": limit})
    return _clean([t for t in data.get("results", []) if _is_by(t.get("artistName", ""), artist)])


def songs_by_artist_id(artist_id, limit=60):
    """Songs by one exact iTunes artist (avoids mixing up artists who share a name)."""
    data = _itunes("lookup", {"id": artist_id, "entity": "song", "limit": limit})
    return _clean([t for t in data.get("results", []) if t.get("artistId") == artist_id])


def find_artist(text):
    """User text -> (artist dict or None, list of similar artist names)."""
    data = _itunes("search", {"term": text, "entity": "musicArtist", "limit": 10})
    artists = data.get("results", [])
    want = _key(text)
    for a in artists:  # exact name first ("jcole" == "J. Cole")
        if _key(a["artistName"]) == want:
            return _artist(a), []
    scored = sorted(((difflib.SequenceMatcher(None, want, _key(a["artistName"])).ratio(), i)
                     for i, a in enumerate(artists)), reverse=True)
    if scored and scored[0][0] >= 0.85:  # small typo, e.g. "billie elish"
        return _artist(artists[scored[0][1]]), []
    return None, list(dict.fromkeys(a["artistName"] for a in artists))[:3]


def _artist(a):
    return {"id": a["artistId"], "name": a["artistName"], "genre": a.get("primaryGenreName") or ""}


def genre_key(text):
    """'Hip-Hop' / 'rap' / 'R&B' -> key in catalog.GENRES, or None."""
    n = normalize(text)
    for key, g in GENRES.items():
        if n == key or n == normalize(g["label"]) or n in (normalize(a) for a in g["aliases"]):
            return key
    return None


def _fetch_many(names):
    """Look up several artists at once (in parallel, to keep the page fast)."""
    found, errors = {}, []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futures = {n: ex.submit(songs_by_name, n) for n in names}
        for n, f in futures.items():
            try:
                found[n] = f.result()
            except Exception as e:  # skip one artist rather than fail the page
                errors.append(e)
                found[n] = []
    return found, errors


def _from_artists(names, total, per_artist, reason):
    """Take `per_artist` songs from each artist in order until we have `total`.
    Artists that iTunes doesn't have are skipped, never replaced by guesses."""
    songs, used, errors, i = [], [], [], 0
    while len(songs) < total and i < len(names):
        need = math.ceil((total - len(songs)) / per_artist)
        batch = names[i:i + need + 1]
        i += len(batch)
        found, errs = _fetch_many(batch)
        errors += errs
        for n in batch:
            if len(songs) >= total:
                break
            picks = _pick(found[n], min(per_artist, total - len(songs)))
            if picks:
                used.append(n)
                songs += [_song(t, reason, n) for t in picks]
    if not songs and errors:
        raise errors[0]
    return songs, used


def _genre_artists(key, energy, exclude=()):
    """Genre artists, mostly from the side that fits the weather mood."""
    g = GENRES[key]
    main, other = (g["calm"], g["energetic"]) if energy == "calm" else (g["energetic"], g["calm"])
    main, other = random.sample(main, len(main)), random.sample(other, len(other))
    ordered = main[:3] + other[:1] + main[3:] + other[1:]
    skip = {_key(e) for e in exclude}
    out = []
    for a in ordered:
        if _key(a) not in skip:
            skip.add(_key(a))
            out.append(a)
    return out


# ---------- the main entry point ----------

def _resolve(text):
    key = genre_key(text)
    if key:
        return {"kind": "genre", "text": text, "key": key, "label": GENRES[key]["label"]}
    artist, similar = find_artist(text)
    if artist:
        return {"kind": "artist", "text": text, **artist,
                "genre_key": ITUNES_GENRE_TO_GENRE.get(normalize(artist["genre"]))}
    # Last try: a genre name iTunes itself uses (e.g. "bachata", "anime")
    data = _itunes("search", {"term": text, "entity": "song", "limit": 100})
    want = normalize(text)
    tracks = _clean([t for t in data.get("results", []) if want in normalize(t.get("primaryGenreName", ""))])
    if len({t["artistName"] for t in tracks}) >= 3:
        return {"kind": "itunes_genre", "text": text, "label": tracks[0]["primaryGenreName"], "tracks": tracks}
    return {"kind": "unknown", "text": text, "similar": similar}


def _songs_for(pref, mood, size):
    """(songs, one-line explanation) for one resolved preference."""
    calmer = "calmer" if mood["energy"] == "calm" else "more upbeat"
    if pref["kind"] == "genre":
        names = _genre_artists(pref["key"], mood["energy"])
        songs, used = _from_artists(names, size, 2 if size >= 6 else 1, f"{pref['label']} pick")
        return _spread(songs), (f"{pref['label']}: songs by {pref['label'].lower()} artists such as "
                                f"{', '.join(used[:4])}. The {mood['name']} weather leans the picks {calmer}.")

    if pref["kind"] == "artist":
        name = pref["name"]
        main = songs_by_artist_id(pref["id"])
        n_related = 0 if not pref["genre_key"] else max(1, round(size * 0.3))
        mine = [_song(t, f"By {name}", name) for t in _pick(main, size - n_related, top=15)]
        related, used = [], []
        if pref["genre_key"] and len(mine) < size:
            label = GENRES[pref["genre_key"]]["label"]
            names = _genre_artists(pref["genre_key"], mood["energy"], exclude=[name])
            related, used = _from_artists(names, size - len(mine), 1, f"Related {label.lower()} pick")
        text = f"{name}: {len(mine)} songs by {name} (found on iTunes, filed under {pref['genre'] or 'music'})"
        if related:
            text += (f", plus {len(related)} songs by other {GENRES[pref['genre_key']]['label'].lower()} "
                     f"artists ({', '.join(used)}) picked to fit the {mood['name']} weather")
        if not mine:
            text = f"We found {name} on iTunes, but no songs with previews, so here are related artists instead"
        return mine + related, text + "."

    if pref["kind"] == "itunes_genre":
        per_artist, picked = {}, []
        for t in pref["tracks"]:
            if per_artist.get(t["artistName"], 0) < 2 and len(picked) < size:
                per_artist[t["artistName"]] = per_artist.get(t["artistName"], 0) + 1
                picked.append(_song(t, f"{pref['label']} pick"))
        return _spread(picked), f"{pref['label']}: songs iTunes files under the {pref['label']} genre."
    return [], ""


def build_playlist(mood, preference=""):
    """Mood dict + the user's music box -> dict with songs and explanations."""
    preference = preference.strip()[:100]
    result = {"songs": [], "summary": [], "notice": None, "suggestions": [], "genre_key": None}

    prefs = []
    if preference:
        first = _resolve(preference)
        prefs = [first]
        # "grunge, J. Cole": several preferences (but "Earth, Wind & Fire" is one artist)
        if first["kind"] == "unknown" and "," in preference:
            prefs = [_resolve(p.strip()) for p in preference.split(",") if p.strip()][:3]

    known = [p for p in prefs if p["kind"] != "unknown"]
    unknown = [p for p in prefs if p["kind"] == "unknown"]

    if known:
        share = math.ceil(PLAYLIST_SIZE / len(known))
        for p in known:
            songs, text = _songs_for(p, mood, share)
            result["songs"] += songs
            if text:
                result["summary"].append(text)
            result["genre_key"] = result["genre_key"] or p.get("key") or p.get("genre_key")
    else:
        names = random.sample(mood["artists"], len(mood["artists"]))
        songs, used = _from_artists(names, PLAYLIST_SIZE, 2, "Weather pick")
        result["songs"] = _spread(songs)
        lead = "You didn't add a music preference, so" if not prefs else "So instead,"
        result["summary"].append(f"{lead} the weather picked every song: artists such as "
                                 f"{', '.join(used[:4])}, whose sound fits a {mood['name']} mood.")

    if unknown:
        missing = " or ".join(f"\"{p['text']}\"" for p in unknown)
        result["notice"] = (f"We couldn't find an artist or genre called {missing} on iTunes. "
                            "Check the spelling, or try a broader genre like \"indie\" or \"hip-hop\".")
        result["suggestions"] = list(dict.fromkeys(s for p in unknown for s in p["similar"]))[:4]
    result["songs"] = result["songs"][:PLAYLIST_SIZE]
    return result
