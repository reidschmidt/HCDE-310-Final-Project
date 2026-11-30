# HW6 Progress

**A user can type their city, see the current weather and a mood we pick from it, get a playlist of songs that match, and save that playlist so it is still there next visit.**

## Flow diagram

![Flow diagram](flow_diagram.png)

## What works now

- Recording: [Screen Recording.mp4](<Screen Recording.mp4>) (full flow: enter city, see weather and songs, save, view saved)

- Home page form (city + optional genre) -> `/generate` -> live Open-Meteo weather -> mood -> live iTunes songs, each with a 30-second preview player, shown on the page.
- "Save playlist" writes to `playlists.json` (keys: playlist_id, name, weather_condition, city, mood, songs). `/saved` reads it back, and it survives an app restart. Each playlist can be deleted.
- Errors: empty city, unknown city, no songs found, or an API failing all show a message on the home page instead of crashing. A missing or damaged JSON file starts as an empty list.
- Changes since P2: Seattle is no longer hardcoded, because the city is typed in and looked up with the Open-Meteo geocoding API. We left out the separate "Favorites" noun and the User noun for now; a favorite is a saved playlist.

## Fixes from P2 feedback

- Switched from urllib/ssl/certifi to `requests`.
- Dropped YouTube entirely (it has a 100-searches/day quota and we don't need music videos). Songs play with iTunes' 30-second preview, which needs no key. We also no longer need `python-dotenv` or a `.env` file for now.
- Tested iTunes on moods, as the teacher suggested: "rainy day acoustic" returns songs *titled* "Rainy Day", and "summer pop" returns songs titled "Summer Pop". So iTunes matches title words, not mood. Our genre/artist box is a plain text add-on to the search and is not tested for quality yet.
- No login or name is collected. Saved playlists are not tied to a person (nothing personal is stored).

## What's left for P3 (priority order)

**Must-have**
1. Better song finding. Try Last.fm mood tags ("rainy day", "chill") for matching songs to moods, since iTunes only matches title words. Test on 3 moods first.
2. Favorite (heart) a single song: new route plus a favorites JSON file, and a favorites page.
3. Use the user's genre/artist preference properly (and decide: does a user-chosen mood replace the weather mood or blend with it?).
4. Show a short "why this mood" line (the depth item: testers should be able to explain how weather and time of day shaped the playlist).
5. Empty, loading and error states for the page, including a song with no preview (right now it shows "No preview available").

**Should-have**
6. Styling and mobile layout to match the P2 mockups.
7. Handle an iTunes preview link that has stopped working.

**Nice-to-have**
8. Mood override by the user (the "breakup day" idea).

## Risks, each with an early test

| Risk | Early test |

| iTunes allows about 20 requests/minute | Click Generate many times quickly and see what the page does |
| iTunes returns songs by title match, not mood | Compare iTunes vs. Last.fm on 3 moods before choosing |
| A saved song's preview link stops working | Save a playlist with a fake preview URL and see what the page does |
| Users may not understand why songs were recommended | Ask testers whether they can explain how the weather influenced their playlist |

## Design decision since P2

We decided to use hidden form fields to pass the generated weather information, mood, and songs from the playlist page to the save route. This means the app does not have to call the weather and iTunes APIs again when a user decides to save a playlist. It makes saving faster and avoids unnecessary API requests. One tradeoff is that hidden form fields can still be modified by a user, so the app should not treat that submitted information as secure or verified. 

## Test plan for P3

| Test # | Who | When |

| 1 | UW student (Jude) who listens to music while walking to class | Will reach by text and will test in person / Dec 1st |
| 2 | UW student (Arvin) who listens to music while exercising | Will reach by text and will test in person / Dec 2nd |
| 3 | UW student (Dara) who listens to music while studying or relaxing | Will reach by text and will test in person / Dec 3rd |

We are making sure to leave a few days after testing to fix what they find before P3 is due.
