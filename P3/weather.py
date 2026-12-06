import math
import time
import unicodedata
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import requests

# Short in-memory cache so repeated searches don't hit the APIs again
# (iTunes in particular only allows about 20 requests a minute).
_CACHE = {}
CACHE_SECONDS = 12 * 60 * 60  # song lists barely change; saves iTunes calls


def get_json(base_url, params, headers=None, cache=True):
    """Every API call goes through here. Raises if the site is down or
    returns an error status, so app.py can show a friendly message."""
    key = (base_url, tuple(sorted(params.items())))
    if cache and key in _CACHE and time.time() - _CACHE[key][0] < CACHE_SECONDS:
        return _CACHE[key][1]
    response = requests.get(base_url, params=params, headers=headers, timeout=20)
    response.raise_for_status()
    data = response.json()
    if cache:
        _CACHE[key] = (time.time(), data)
    return data


def normalize(text):
    """'Île-de-France ' -> 'ile-de-france'. Lowercase, no accents or dots."""
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.lower().replace(".", "").split())


# Open-Meteo returns a number, so we translate it to words
WEATHER_CODES = {
    0: "clear", 1: "mostly clear", 2: "partly cloudy", 3: "overcast",
    45: "foggy", 48: "foggy", 51: "drizzle", 53: "drizzle", 55: "drizzle",
    56: "freezing drizzle", 57: "freezing drizzle",
    61: "rain", 63: "rain", 65: "heavy rain", 66: "freezing rain", 67: "freezing rain",
    71: "snow", 73: "snow", 75: "heavy snow", 77: "snow grains",
    80: "rain showers", 81: "rain showers", 82: "heavy rain showers",
    85: "snow showers", 86: "snow showers",
    95: "thunderstorm", 96: "thunderstorm", 99: "thunderstorm",
}

US_STATES = {
    "al": "alabama", "ak": "alaska", "az": "arizona", "ar": "arkansas", "ca": "california",
    "co": "colorado", "ct": "connecticut", "de": "delaware", "fl": "florida", "ga": "georgia",
    "hi": "hawaii", "id": "idaho", "il": "illinois", "in": "indiana", "ia": "iowa",
    "ks": "kansas", "ky": "kentucky", "la": "louisiana", "me": "maine", "md": "maryland",
    "ma": "massachusetts", "mi": "michigan", "mn": "minnesota", "ms": "mississippi",
    "mo": "missouri", "mt": "montana", "ne": "nebraska", "nv": "nevada", "nh": "new hampshire",
    "nj": "new jersey", "nm": "new mexico", "ny": "new york", "nc": "north carolina",
    "nd": "north dakota", "oh": "ohio", "ok": "oklahoma", "or": "oregon", "pa": "pennsylvania",
    "ri": "rhode island", "sc": "south carolina", "sd": "south dakota", "tn": "tennessee",
    "tx": "texas", "ut": "utah", "vt": "vermont", "va": "virginia", "wa": "washington",
    "wv": "west virginia", "wi": "wisconsin", "wy": "wyoming", "dc": "district of columbia",
}

# Other ways people write a country -> its 2-letter code
COUNTRY_ALIASES = {
    "usa": "US", "us": "US", "united states": "US", "united states of america": "US",
    "america": "US", "uk": "GB", "united kingdom": "GB", "great britain": "GB",
    "britain": "GB", "england": "GB", "scotland": "GB", "wales": "GB",
    "northern ireland": "GB", "uae": "AE", "south korea": "KR", "korea": "KR",
    "czech republic": "CZ", "czechia": "CZ", "holland": "NL", "the netherlands": "NL",
}


def _qualifier_matches(qualifier, place):
    """Does 'WA' / 'Washington' / 'USA' / 'Hungary' describe this place?"""
    q = normalize(qualifier)
    fields = [normalize(place.get(k, "")) for k in ("admin1", "admin2", "admin3", "country")]
    code = (place.get("country_code") or "").lower()
    if q == code:
        return True
    if COUNTRY_ALIASES.get(q, "").lower() == code:
        return True
    if code == "us" and US_STATES.get(q) == fields[0]:
        return True
    for f in fields:
        if not f:
            continue
        if q == f or (len(q) >= 3 and (q in f or f in q)):
            return True
    return False


def _label(place):
    """'Tacoma, Washington, United States' (no repeats like 'Budapest, Budapest')."""
    parts = []
    for p in (place.get("name"), place.get("admin1"), place.get("country")):
        if p and p not in parts:
            parts.append(p)
    return ", ".join(parts)


def _split_query(query):
    """'Port Angeles, WA' -> ('Port Angeles', ['WA']).
    Also accepts 'Port Angeles WA' when the last word is a state or country."""
    parts = [p.strip() for p in query.split(",") if p.strip()]
    if not parts:
        return "", []
    if len(parts) == 1:
        words = parts[0].split()
        if len(words) > 1 and (normalize(words[-1]) in US_STATES or normalize(words[-1]) in COUNTRY_ALIASES):
            return " ".join(words[:-1]), [words[-1]]
    return parts[0], parts[1:]


class LocationError(Exception):
    """A location we couldn't pin down. Carries suggestions to show."""
    def __init__(self, message, suggestions=None):
        super().__init__(message)
        self.suggestions = suggestions or []


def find_place(query):
    """'Tacoma, WA' -> place dict with name/region/country/lat/lon.
    Raises LocationError with a helpful message if we can't tell where."""
    name, qualifiers = _split_query(query)
    if not name:
        raise LocationError("Please tell us where you're listening, for example \"Seattle, WA, USA\".")

    params = {"name": name, "count": 30, "language": "en", "format": "json"}
    for q in qualifiers:  # a known country lets Open-Meteo search just that country
        code = COUNTRY_ALIASES.get(normalize(q)) or (q.upper() if len(q.strip()) == 2 and normalize(q) not in US_STATES else None)
        if code:
            params["countryCode"] = code
    data = get_json("https://geocoding-api.open-meteo.com/v1/search", params)
    results = data.get("results") or []
    if not results and "countryCode" in params:  # maybe the 2 letters weren't a country after all
        params.pop("countryCode")
        results = get_json("https://geocoding-api.open-meteo.com/v1/search", params).get("results") or []

    # Prefer real towns and cities over mountains, lakes, airports...
    towns = [r for r in results if (r.get("feature_code") or "").startswith("PPL")] or results
    if not towns:
        raise LocationError(f"We couldn't find a place called \"{name}\". Check the spelling, "
                            "or add the state or country, like \"Port Angeles, WA\".")

    # Exact-name matches first; Open-Meteo already puts big cities first
    towns.sort(key=lambda r: normalize(r["name"]) != normalize(name))
    matches = [r for r in towns if all(_qualifier_matches(q, r) for q in qualifiers)]
    if not matches:
        where = ", ".join(qualifiers)
        suggestions = list(dict.fromkeys(_label(r) for r in towns[:4]))
        raise LocationError(f"We found places called \"{name}\", but none in \"{where}\". "
                            "Did you mean one of these?", suggestions)

    best = matches[0]
    same_name = [r for r in towns if normalize(r["name"]) == normalize(best["name"])]
    # Other places with the same name, so the user can switch if we guessed wrong
    others = [] if qualifiers else list(dict.fromkeys(
        _label(r) for r in same_name if r is not best and _label(r) != _label(best)))[:3]
    return {
        "name": best["name"],
        "region": best.get("admin1") or "",
        "county": best.get("admin2") or "",
        "country": best.get("country") or "",
        "country_code": best.get("country_code") or "",
        "label": _label(best),
        "lat": best["latitude"],
        "lon": best["longitude"],
        "timezone": best.get("timezone") or "",
        # True when this is the biggest place with this name (MusicBrainz
        # only knows area names, so we're stricter for smaller namesakes)
        "is_primary": bool(same_name) and same_name[0] is best,
        "alternatives": others,
    }


def get_weather(place):
    """Place dict (from find_place) -> weather dict for those coordinates.
    Uses Open-Meteo; if it refuses (for example its free per-IP limit is used
    up on PythonAnywhere's shared IP), falls back to MET Norway.
    Raises on network errors if both fail; app.py catches those."""
    try:
        return _open_meteo_weather(place)
    except (requests.RequestException, KeyError, ValueError) as first_error:
        try:
            return _met_norway_weather(place)
        except (requests.RequestException, KeyError, ValueError, IndexError):
            raise first_error


def _open_meteo_weather(place):
    data = get_json("https://api.open-meteo.com/v1/forecast", {
        "latitude": place["lat"],
        "longitude": place["lon"],
        "current": "temperature_2m,precipitation,weather_code,is_day",
        "temperature_unit": "fahrenheit",
        "timezone": "auto",  # so "time" is the local time there
    }, cache=False)
    current = data["current"]
    try:
        local_time = datetime.fromisoformat(current["time"]).strftime("%I:%M %p").lstrip("0")
    except (KeyError, ValueError):
        local_time = ""
    return {
        "city": place["label"],
        "temp": round(current["temperature_2m"]),
        "precipitation": current["precipitation"],
        "condition": WEATHER_CODES.get(current["weather_code"], "unknown"),
        "is_day": current["is_day"] == 1,
        "local_time": local_time,
    }


# ---------- backup: MET Norway (free, worldwide, no key) ----------

MET_HEADERS = {"User-Agent": "WeatherTunesStudentApp/1.1 (student class project)"}


def _met_condition(symbol):
    """MET symbol like 'lightrainshowers_night' -> one of our condition words."""
    s = symbol.split("_")[0]
    if "thunder" in s:
        return "thunderstorm"
    simple = {"clearsky": "clear", "fair": "mostly clear", "partlycloudy": "partly cloudy",
              "cloudy": "overcast", "fog": "foggy"}
    if s in simple:
        return simple[s]
    if "sleet" in s:
        return "freezing rain"
    if "snow" in s:
        return "heavy snow" if s.startswith("heavy") else "snow showers" if "showers" in s else "snow"
    if "rain" in s:
        if "showers" in s:
            return "heavy rain showers" if s.startswith("heavy") else "rain showers"
        return "heavy rain" if s.startswith("heavy") else "drizzle" if s.startswith("light") else "rain"
    return "unknown"


def _sun_is_up(lat, lon, when):
    """Rough sun position (good to a few minutes) for day/night."""
    n = when.timetuple().tm_yday
    decl = math.radians(23.44) * math.sin(2 * math.pi * (284 + n) / 365)
    hours = when.hour + when.minute / 60 + lon / 15  # local solar time
    angle = math.radians(15 * (hours - 12))
    lat_r = math.radians(lat)
    elevation = math.asin(math.sin(lat_r) * math.sin(decl)
                          + math.cos(lat_r) * math.cos(decl) * math.cos(angle))
    return math.degrees(elevation) > -0.83


def _met_norway_weather(place):
    data = get_json("https://api.met.no/weatherapi/locationforecast/2.0/compact", {
        "lat": round(place["lat"], 4), "lon": round(place["lon"], 4),
    }, headers=MET_HEADERS, cache=False)
    now = data["properties"]["timeseries"][0]["data"]
    next_hour = now.get("next_1_hours") or now.get("next_6_hours") or {}
    symbol = next_hour.get("summary", {}).get("symbol_code", "")
    utc_now = datetime.now(timezone.utc)
    if symbol.endswith("_day"):
        is_day = True
    elif symbol.endswith(("_night", "_polartwilight")):
        is_day = False
    else:
        is_day = _sun_is_up(place["lat"], place["lon"], utc_now)
    try:
        local_time = utc_now.astimezone(ZoneInfo(place["timezone"])).strftime("%I:%M %p").lstrip("0")
    except Exception:  # unknown time zone, or no time zone data on this computer
        local_time = ""
    return {
        "city": place["label"],
        "temp": round(now["instant"]["details"]["air_temperature"] * 9 / 5 + 32),
        "precipitation": next_hour.get("details", {}).get("precipitation_amount", 0),
        "condition": _met_condition(symbol),
        "is_day": is_day,
        "local_time": local_time,
    }
