# Context for Copilot

## Who we are
We're a pair of design students in HCDE 310, learning Python and Flask.

## How we work with AI (Stage 4: spec first)
- Don't write specs or checks for us. Before writing code, ask us for what it should do, its inputs and outputs, and 2 or 3 checks, then wait for our answer. After we write them, you may point out what's missing.
- Build in small pieces. Before you change files, tell us which ones. Don't commit.

## How we like to work
- Work in small, manageable pieces rather than generating or changing large amounts of code at once.
- Explain technical concepts and code changes in beginner-friendly language because we're still learning Python and Flask.
- When making changes, identify the exact file and explain what needs to be added, removed, or changed.
- Keep existing code and project structure intact unless a change is necessary.
- After implementing something, explain how to run and test it.
- Do not assume we understand unfamiliar Python, Flask, API, or Git concepts. Explain them when they are relevant.

## Our project
Weather Tunes (in `P3/`) is a Flask app for UW students who listen to music throughout the day. A user enters a location ("Seattle, WA, USA") and an optional genre or artist. The app gets the current weather there, picks a mood, and builds a playlist of about 10 songs with 30-second previews. A separate "Sounds From Your Location" section lists artists from that place. It is deployed at https://jaydenasianlow.pythonanywhere.com.

External APIs (all free, no keys):
- **Open-Meteo:** geocoding (city/state/country to coordinates) and current weather. If the forecast call fails or hits its free limit, we fall back to **MET Norway** (api.met.no).
- **iTunes Search API:** songs, artwork and preview URLs. Limit is about 20 requests a minute, so responses are cached.
- **MusicBrainz:** artists by area, for "Sounds From Your Location". Limit is 1 request a second and it needs a User-Agent.

Files:
- `app.py`: Flask routes (`/`, `/generate`, `/local-sounds`, `/save`, `/saved`, `/delete/<id>`) and friendly error messages.
- `weather.py`: location lookup (`find_place`), weather (`get_weather`) and the shared `get_json` helper with a cache.
- `playlist.py`: weather to mood (`pick_mood`) and background photo.
- `catalog.py`: genres with aliases and artists, moods, and photo credits.
- `music.py`: iTunes searches and `build_playlist`, which respects the requested artist or genre.
- `local_music.py`: MusicBrainz lookup checked against iTunes.
- `storage.py` and `playlists.json`: saved playlists (`playlist_id`, `name`, `city`, `weather_condition`, `mood`, `songs`).
- `templates/`, `static/style.css`, `static/player.js` (one shared audio player, so only one preview plays at a time).
- `test_app.py`: pytest checks using fake API data. Run with `python -m pytest`.

## Decided
- Name and look: "Weather Tunes", plain flat design with real weather photos as backgrounds (no gradients or emoji).
- Moods come from condition, temperature and day/night. The user's genre or artist always wins over the mood.
- No accounts. Saved playlists live in `playlists.json`.
- Changes from our 4 user tests are listed in `P3/testing.md`.

## Wrap up
When we say "wrap up": add an entry to ai_use.md with the date and the files and functions you wrote or changed, one line each, starting with "AI draft: check me." Leave "Reflection:" blank. Suggest a commit message. Don't commit until we say yes.