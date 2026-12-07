# Weather Tunes

Weather Tunes is a Flask web application that creates music playlists based on the current weather in a user's selected location and their music preferences. Users enter a city, optionally provide a favorite genre or artist, and receive approximately 10 song recommendations with available 30 second previews. The app also includes a separate section for discovering artists connected to the user's location.

## Who It's For

Weather Tunes is designed for UW students who listen to music throughout the day, including while walking to class, studying, or relaxing. These students often rely on familiar artists and playlists, making it difficult to discover new music that fits their current mood, activities, or surroundings. Searching through music manually can also take time, and existing music discovery tools do not necessarily connect recommendations to local weather. Weather Tunes addresses this problem by combining weather information and music discovery into one experience.

## What Users Get

Weather Tunes brings together information from multiple sources to create a more personalized music discovery experience.

Users can:

- Generate a playlist of approximately 10 songs based on the current weather in a selected city.
- Enter an optional favorite genre or artist to influence their recommendations.
- View the current temperature, weather conditions, and the mood selected for their playlist.
- Listen to available 30 second song previews, shuffle recommendations, and find more songs like a particular recommendation.
- Save playlists and return to them later.
- Discover artists associated with their selected location through a separate **Sounds From Your Location** section.

Instead of checking the weather in one tab and searching for music in another, Weather Tunes combines these experiences. It also connects local artist discovery to the user's selected location, providing an additional way to explore music.

## Design Choices and Why

### Platform and Timing

We chose to build Weather Tunes as a Flask web application so users can interact with it through a browser. The application runs locally during development and can be deployed to PythonAnywhere for public access. Users do not need to install a separate application or create an account.
Weather Tunes generates recommendations when users submit a city and optional music preference, making the experience available whenever they want to discover music.

### Personalization

The location determines the weather data used to select a playlist mood. Users can also enter a favorite genre or artist to guide the recommendations. Keeping this field optional allows users to either explore music based on weather alone or have more control over the results.

### Separate Local Music Discovery

We added a separate section called **Sounds From Your Location** to highlight artists connected to the selected city or region. This feature uses MusicBrainz information about artists' locations and checks their music against iTunes. Keeping it separate prevents local artist discovery from interfering with the main weather based playlist. This feature was added after our testing sessions.

### Saving Information

Users can save playlists with a custom name. Saved playlists are stored in a local `playlists.json` file, allowing users to revisit or delete them later. The app does not require user accounts or store personal profiles.

### Handling Errors

We designed the app to provide helpful feedback when something goes wrong:

- If a location is unclear or cannot be found, users receive an error message and can try a more specific location.
- If Open-Meteo's weather forecast is unavailable or over its request limit, the app automatically uses MET Norway instead. If both fail, users are told to try again later, and the real error is written to the server's error log.
- If a music preference cannot be matched, the app can display an explanation and related suggestions.
- If iTunes is temporarily unavailable or receives too many requests, users are informed that they should try again later.
- If MusicBrainz is unavailable, the main playlist can still load independently. Users can retry the local artist section.
- If no local artists can be verified, the section explains that no matching results were found.
- Songs without available previews are labeled, and users can still view the song information.

## Technical Choices and Why

Weather Tunes uses four external resources:

### 1. Open-Meteo — Geocoding and Weather

We use Open-Meteo to convert a user's location into geographic coordinates and retrieve current weather information. This allows the app to support different cities rather than relying on a single hardcoded location. Temperature, weather conditions, and day or night information help determine the playlist mood.

### 2. iTunes Search API — Music Recommendations

We use the iTunes Search API to find songs, artists, album artwork, and available preview URLs. It allows users to explore music without requiring an API key. We also use it to verify artists found through MusicBrainz and retrieve their songs.

### 3. MusicBrainz — Location Based Artist Discovery

MusicBrainz is our additional depth resource. We use its artist and area information to identify musicians associated with a selected city or region. We then check potential matches against iTunes to reduce incorrect artist matches. This powers the separate Sounds From Your Location feature.

### 4. MET Norway — Backup Weather

MET Norway's Locationforecast API (api.met.no) is our backup weather source. If Open-Meteo's forecast is unavailable or over its free request limit, the app gets the current temperature, conditions and precipitation from MET Norway instead, so playlists still load. We added it after the deployed site started failing: free PythonAnywhere accounts share one outgoing IP address, so other users could use up Open-Meteo's per-IP limit. MET Norway is free worldwide and is on PythonAnywhere's free-account allowlist.

All four resources are free to access and do not require API keys.

### JSON Storage

We use `playlists.json` to store playlists that users choose to save. Each saved playlist includes:

- `playlist_id`: Unique identifier for the playlist.
- `name`: User-selected playlist name.
- `city`: Location used to generate the playlist.
- `weather_condition`: Weather when the playlist was generated.
- `mood`: Mood selected from the weather information.
- `songs`: List of recommended songs and their available information.

This allows users to revisit saved playlists without needing a database or account system.

## How to Run It

### Requirements

- Python 3.10 or newer.
- Git.
- An internet connection to access the external APIs.

### Setup

1. Clone the repository:

   git clone https://github.com/reidschmidt/HCDE-310-Final-Project.git

2. Navigate into the project folder containing `app.py`:

   cd HCDE-310-Final-Project/P3

3. Create a virtual environment:

   python -m venv .venv

4. Activate the virtual environment.

   **Windows:**

   .venv\Scripts\activate

   **Mac/Linux:**

   source .venv/bin/activate

5. Install the required packages:

   pip install -r requirements.txt

6. Run the application:

   python app.py

7. Open the application in your browser:

   http://127.0.0.1:5000

No `.env` file is required to run the application. See `.env.example` for the optional `MUSICBRAINZ_CONTACT` setting.

### Running the Tests

With the virtual environment active, run:

   python -m pytest

The tests in `test_app.py` use fake API data, so they run offline and don't use up the iTunes request limit. There are 32 checks covering location lookup, weather-to-mood rules, artist and genre matching, the Flask pages, saving and deleting playlists, and the MET Norway weather backup. The full list with pass/fail results is in [`testing.md`](testing.md).

### Deployment

Weather Tunes includes instructions for deployment through PythonAnywhere. Deployment allows users to access the application online through a public URL rather than running it locally. The deployment instructions and WSGI configuration are included in:

- `deploy.md`
- `pythonanywhere_wsgi.py`

**Deployed application:** https://jaydenasianlow.pythonanywhere.com

## Hand-Written vs. AI-Generated Work

We made the project decisions, chose the APIs, planned the features and ran user testing, while AI tools wrote and debugged most of the code (details in [`ai_use.md`](ai_use.md)).

## Limitations

1. **Music recommendation accuracy:** Some recommendations may not perfectly match a user's requested artist, genre, or weather mood. Music search results and genre information depend on what iTunes provides.
2. **Similar weather, similar playlists:** Different cities with similar weather and day/night conditions can receive similar mood selections and music recommendations.
3. **Limited song previews:** Not every song returned by iTunes has an available preview, so some songs cannot be played directly in the app.
4. **Incomplete local artist information:** MusicBrainz does not contain complete information for every artist or location. Some cities may return few or no local artists, and the service can also be temporarily unavailable due to rate limits.

## Next Steps

1. **Improve artist and genre matching:** User testing showed that some specific artist and genre requests did not return the expected songs. We would continue improving search accuracy so recommendations better reflect the user's actual input, especially for specific artists and genres.
2. **Make recommendations more distinct:** Testers noticed that different cities could produce similar playlists when they shared similar weather or time conditions. We would improve the mood and recommendation system to create more variety while still reflecting local weather.
3. **Expand local music discovery:** We would improve the range of artists found through MusicBrainz and make it easier to discover more musicians connected to a user's location.

## Demo Video Link

[Demo Video](demo_video.mp4) 
