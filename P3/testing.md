# Weather Tunes – Testing

## 1. Testing with People

We tested Weather Tunes with four students who represent our target audience of UW students who listen to music throughout the day, enjoy discovering new music, and use music to match their moods or activities.

### Participant 1

- **Audience:** A student who listens to music throughout the day and enjoys discovering different genres.
- **What we asked them to do:** Generate a playlist for Seattle, customize it with a music preference, explore the recommendations, and save the playlist.
- **What we observed:** They were unsure whether he needed to specify a state or country when entering a city. They also felt some recommendations did not accurately represent the requested genre, particularly grunge music.
- **Change made:** We improved location input to support more specific locations, such as city, state, and country. We also worked on improving genre matching.

### Participant 2

- **Audience:** A student who regularly listens to music while doing everyday activities and enjoys finding songs that fit their surroundings.
- **What we asked them to do:** Generate playlists for different cities, explore the recommendations, play songs, and save a playlist.
- **What we observed:** The app was straightforward to use, but its purpose was not immediately clear without an explanation. They also noticed that two cities could produce similar playlists because they shared the same day/night mood. They suggested adding location based music discovery.
- **Change made:** We added a clearer introduction to the homepage and created a separate **Sounds From Your Location** section to help users discover local artists.

### Participant 3

- **Audience:** A student who enjoys listening to different artists and genres and uses music throughout the day.
- **What we asked them to do:** Generate a playlist using a specific artist, explore the results, and save their playlist.
- **What we observed:** They wanted more information explaining how the website generates recommendations. They also had difficulty getting the app to recognize specific artists, including a Mexican singer and a popular American artist.
- **Change made:** We improved the homepage instructions and input labels to explain how users can enter a genre or artist. We also worked on making artist searches more accurate.

### Participant 4

- **Audience:** A student who enjoys listening to music and discovering songs that match their interests.
- **What we asked them to do:** Generate a playlist, explore the recommended songs, and identify features they would want to use.
- **What we observed:** They found the app relatively straightforward, and most recommendations matched the expected mood. However, a few songs did not fit the vibe as well as expected. They also suggested adding a way to discover more songs similar to a particular recommendation.
- **Change made:** We added a **More Like This** option to help users discover additional songs related to a recommendation.

### Overall Findings

Testing showed that users generally found Weather Tunes straightforward, but they wanted clearer instructions, more accurate artist and genre recommendations, and additional ways to discover music. Their feedback helped guide improvements to the homepage, location input, music search, and local artist discovery.

## 2. Run check

Our friend Moe tested the website on his computer and it worked, he did not get stuck. We gave him the same link to the website that can be found in the README.

## 3. Tests

Our checks are in `test_app.py` and run with `python -m pytest`. They use fake API data, so they run offline. Result of our latest run: **32 passed, 0 failed.**

| # | Check | What it tests | Result |
|---|---|---|---|
| 1 | `test_state_picks_the_right_tacoma` | "Tacoma, Virginia" picks Virginia's Tacoma and its coordinates, not Washington's | Pass |
| 2 | `test_state_abbreviation_and_no_comma` | "Tacoma, WA" and "Tacoma WA" both work | Pass |
| 3 | `test_city_alone_offers_other_places_with_same_name` | A city alone picks the biggest match and offers the others (no mountains) | Pass |
| 4 | `test_wrong_state_gives_helpful_error` | "Tacoma, Oregon" gives an error with suggestions | Pass |
| 5 | `test_pick_mood` (6 cases) | Rain, overcast night, hot, storm and snow each get the right mood and background photo | Pass (6/6) |
| 6 | `test_genre_names_and_aliases` (6 cases) | "rap", "Hip-Hop", "corridos" etc. map to a genre; "J. Cole" is treated as an artist | Pass (6/6) |
| 7 | `test_artist_matching_is_exact` | Punctuation, accents and collaborations match; partial words don't | Pass |
| 8 | `test_clean_drops_karaoke_and_repeats` | Karaoke versions and repeats are removed; live versions go last | Pass |
| 9 | `test_genre_playlist_only_uses_artists_from_that_genre` | A "grunge" playlist has 10 songs, all by grunge artists | Pass |
| 10 | `test_local_artist_genre_check` | A rock band isn't matched to a merengue artist with the same name | Pass |
| 11 | `test_home_page_explains_the_app` | Home page shows the new labels and "Generate My Playlist" | Pass |
| 12 | `test_empty_city_shows_error` | Submitting with no city shows a clear error | Pass |
| 13 | `test_generate_shows_weather_and_songs` | Playlist page shows the place, temperature, songs and rain photo | Pass |
| 14 | `test_api_down_shows_friendly_message` | If the internet or an API is down, a friendly message shows instead of a crash | Pass |
| 15 | `test_save_and_delete_playlist` | A playlist can be saved, listed and deleted | Pass |
| 16 | `test_weather_falls_back_to_met_norway` | If Open-Meteo refuses, the weather comes from MET Norway | Pass |
| 17 | `test_met_symbols_map_to_our_conditions` (6 cases) | MET Norway's weather names map to our conditions | Pass (6/6) |
