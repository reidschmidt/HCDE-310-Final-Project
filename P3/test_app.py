"""Tests for Weather Tunes. Run with:  python -m pytest

These tests never call the real APIs. Where the app would ask Open-Meteo or
iTunes for data, we hand it a small fake answer instead, so the tests are
fast, work offline and don't use up iTunes' ~20 requests a minute.
"""
import json

import pytest

import app as weather_app
import music
import playlist
import storage
import weather
from local_music import _genre_agrees


# ---------- fake API data ----------

# What Open-Meteo's geocoding search returns for "Tacoma" (trimmed)
FAKE_TACOMA = {"results": [
    {"name": "Tacoma", "admin1": "Washington", "admin2": "Pierce", "country": "United States",
     "country_code": "US", "latitude": 47.25, "longitude": -122.44, "feature_code": "PPLA2"},
    {"name": "Tacoma", "admin1": "Virginia", "admin2": "Wise", "country": "United States",
     "country_code": "US", "latitude": 36.94, "longitude": -82.62, "feature_code": "PPL"},
    {"name": "Tacoma Peak", "admin1": "Washington", "country": "United States",
     "country_code": "US", "latitude": 48.4, "longitude": -117.4, "feature_code": "MT"},
]}


def fake_geocoding(url, params, **kwargs):
    return FAKE_TACOMA


def song(title, artist, genre="Rock", preview="https://example.com/p.m4a"):
    """A track shaped like an iTunes search result."""
    return {"wrapperType": "track", "kind": "song", "trackId": abs(hash(title + artist)),
            "trackName": title, "artistName": artist, "collectionName": "Album",
            "primaryGenreName": genre, "previewUrl": preview, "artworkUrl100": ""}


# ---------- 1. Location: "City, State" finds the right place ----------

def test_state_picks_the_right_tacoma(monkeypatch):
    monkeypatch.setattr(weather, "get_json", fake_geocoding)
    place = weather.find_place("Tacoma, Virginia")
    assert place["label"] == "Tacoma, Virginia, United States"
    assert place["lat"] == 36.94  # weather is fetched for these coordinates


def test_state_abbreviation_and_no_comma(monkeypatch):
    monkeypatch.setattr(weather, "get_json", fake_geocoding)
    assert weather.find_place("Tacoma, WA")["region"] == "Washington"
    assert weather.find_place("Tacoma WA")["region"] == "Washington"


def test_city_alone_offers_other_places_with_same_name(monkeypatch):
    monkeypatch.setattr(weather, "get_json", fake_geocoding)
    place = weather.find_place("Tacoma")
    assert place["region"] == "Washington"              # the biggest one first
    assert "Tacoma, Virginia, United States" in place["alternatives"]
    assert all("Peak" not in alt for alt in place["alternatives"])  # mountains aren't towns


def test_wrong_state_gives_helpful_error(monkeypatch):
    monkeypatch.setattr(weather, "get_json", fake_geocoding)
    with pytest.raises(weather.LocationError) as err:
        weather.find_place("Tacoma, Oregon")
    assert "none in \"Oregon\"" in str(err.value)
    assert "Tacoma, Washington, United States" in err.value.suggestions


# ---------- 2. Mood and background photo follow the weather ----------

@pytest.mark.parametrize("condition, is_day, temp, mood_key, photo", [
    ("rain", False, 50, "rain_night", "rain-night"),
    ("rain", True, 50, "rain_day", "rain"),
    ("overcast", False, 43, "night_mild", "cloudy"),   # cloudy night: grey sky, not stars
    ("clear", True, 90, "hot", "sunny"),
    ("thunderstorm", True, 70, "storm", "storm"),
    ("snow", True, 28, "snow", "snow"),
])
def test_pick_mood(condition, is_day, temp, mood_key, photo):
    w = {"city": "Tacoma, Washington", "temp": temp, "condition": condition,
         "is_day": is_day, "local_time": "9:00 PM"}
    mood = playlist.pick_mood(w)
    assert mood["key"] == mood_key
    assert mood["photo"] == photo
    assert "Tacoma" in mood["why"]  # the "Why these songs?" text names the city


# ---------- 3. Music matching ----------

@pytest.mark.parametrize("text, key", [
    ("grunge", "grunge"), ("Hip-Hop", "hip hop"), ("rap", "hip hop"),
    ("R&B", "r&b"), ("corridos", "regional mexican"), ("J. Cole", None),
])
def test_genre_names_and_aliases(text, key):
    assert music.genre_key(text) == key


def test_artist_matching_is_exact():
    assert music._is_by("J. Cole", "j cole")              # punctuation doesn't matter
    assert music._is_by("J. Cole & Lil Baby", "J. Cole")  # collaborations count
    assert music._is_by("Vicente Fernández", "vicente fernandez")  # accents don't matter
    assert not music._is_by("Black Hole Sun Band", "Hole")         # no partial-word matches


def test_clean_drops_karaoke_and_repeats():
    tracks = [song("Lithium", "Nirvana"),
              song("Lithium (Remastered)", "Nirvana"),           # same song again
              song("Lithium (Karaoke Version)", "Nirvana"),
              song("In Bloom (Live)", "Nirvana"),
              song("Come As You Are", "Nirvana")]
    titles = [t["trackName"] for t in music._clean(tracks)]
    assert titles == ["Lithium", "Come As You Are", "In Bloom (Live)"]  # live versions go last


def test_genre_playlist_only_uses_artists_from_that_genre(monkeypatch):
    def fake_songs_by_name(artist, limit=30):
        return [song(f"{artist} song {i}", artist) for i in range(5)]
    monkeypatch.setattr(music, "songs_by_name", fake_songs_by_name)
    mood = {"name": "mellow", "energy": "calm", "artists": ["Clairo"]}

    result = music.build_playlist(mood, "grunge")

    grunge_artists = set(music.GENRES["grunge"]["calm"] + music.GENRES["grunge"]["energetic"])
    assert len(result["songs"]) == music.PLAYLIST_SIZE
    assert all(s["artist"] in grunge_artists for s in result["songs"])
    assert result["genre_key"] == "grunge"


def test_local_artist_genre_check():
    # a rock band from MusicBrainz shouldn't match a merengue artist with the same name
    assert _genre_agrees("Hard Rock", ["rock", "progressive rock"])
    assert not _genre_agrees("Merengue", ["rock", "progressive rock"])


# ---------- 4. The Flask pages ----------

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "FILE", tmp_path / "playlists.json")  # don't touch real saves
    weather_app.app.config["TESTING"] = True
    return weather_app.app.test_client()


def test_home_page_explains_the_app(client):
    html = client.get("/").get_data(as_text=True)
    assert "Where are you listening?" in html
    assert "What music do you like?" in html
    assert "Generate My Playlist" in html


def test_empty_city_shows_error(client):
    html = client.get("/generate?city=&genre=grunge").get_data(as_text=True)
    assert "Please tell us where you" in html


def test_generate_shows_weather_and_songs(client, monkeypatch):
    place = {"name": "Seattle", "region": "Washington", "county": "King", "country": "United States",
             "country_code": "US", "label": "Seattle, Washington, United States",
             "lat": 47.6, "lon": -122.3, "is_primary": True, "alternatives": []}
    monkeypatch.setattr(weather, "find_place", lambda city: place)
    monkeypatch.setattr(weather, "get_weather", lambda p: {
        "city": p["label"], "temp": 48, "precipitation": 1.2, "condition": "rain",
        "is_day": True, "local_time": "2:00 PM"})
    monkeypatch.setattr(music, "build_playlist", lambda mood, pref: {
        "songs": [music._song(song("Nutshell", "Alice In Chains"), "Grunge pick")],
        "summary": ["Grunge: songs by grunge artists."], "notice": None,
        "suggestions": [], "genre_key": "grunge"})

    html = client.get("/generate?city=Seattle&genre=grunge").get_data(as_text=True)
    assert "Seattle, Washington, United States" in html
    assert "48°F" in html
    assert "Nutshell" in html
    assert "img/rain.jpg" in html  # rainy day gets the rain photo


def test_api_down_shows_friendly_message(client, monkeypatch):
    import requests

    def broken(city):
        raise requests.ConnectionError("no internet")
    monkeypatch.setattr(weather, "find_place", broken)
    html = client.get("/generate?city=Seattle").get_data(as_text=True)
    assert "service isn&#39;t responding right now" in html  # ' is escaped in HTML


def test_save_and_delete_playlist(client):
    songs = [music._song(song("Black", "Pearl Jam"), "Grunge pick")]
    w = {"city": "Seattle, Washington", "condition": "rain", "temp": 48, "is_day": True}
    client.post("/save", data={"name": "Rainy grunge", "weather": json.dumps(w),
                               "songs": json.dumps(songs), "mood": "cozy and moody"})

    saved = storage.load_playlists()
    assert len(saved) == 1 and saved[0]["name"] == "Rainy grunge"
    assert "Rainy grunge" in client.get("/saved").get_data(as_text=True)

    client.post(f"/delete/{saved[0]['playlist_id']}")
    assert storage.load_playlists() == []


# ---------- 5. Backup weather service ----------

def test_weather_falls_back_to_met_norway(monkeypatch):
    """If Open-Meteo refuses (e.g. its free limit is used up), MET Norway is used."""
    import requests

    def fake_get_json(url, params, **kwargs):
        if "open-meteo" in url:
            raise requests.HTTPError("429 Too Many Requests")
        return {"properties": {"timeseries": [{"data": {
            "instant": {"details": {"air_temperature": 10.0}},
            "next_1_hours": {"summary": {"symbol_code": "lightrainshowers_night"},
                             "details": {"precipitation_amount": 0.4}}}}]}}
    monkeypatch.setattr(weather, "get_json", fake_get_json)
    place = {"label": "Seattle, Washington, United States", "lat": 47.6, "lon": -122.3,
             "timezone": "America/Los_Angeles"}
    w = weather.get_weather(place)
    assert w["temp"] == 50                      # 10°C -> 50°F
    assert w["condition"] == "rain showers"
    assert w["is_day"] is False


@pytest.mark.parametrize("symbol, condition", [
    ("clearsky_day", "clear"), ("cloudy", "overcast"), ("heavyrainandthunder", "thunderstorm"),
    ("lightsnow", "snow"), ("fog", "foggy"), ("lightrain", "drizzle"),
])
def test_met_symbols_map_to_our_conditions(symbol, condition):
    assert weather._met_condition(symbol) == condition
