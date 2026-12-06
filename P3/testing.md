# Weather Tunes – Testing

## 1. Testing with People

We tested Weather Tunes with four students who represent our target audience of UW students who listen to music throughout the day, enjoy discovering new music, and use music to match their moods or activities.

### Participant 1 – Jonah

- **Audience:** A student who listens to music throughout the day and enjoys discovering different genres.
- **What we asked them to do:** Generate a playlist for Seattle, customize it with a music preference, explore the recommendations, and save the playlist.
- **What we observed:** He was unsure whether he needed to specify a state or country when entering a city. He also felt some recommendations did not accurately represent the requested genre, particularly grunge music.
- **Change made:** We improved location input to support more specific locations, such as city, state, and country. We also worked on improving genre matching.

### Participant 2 – Jude

- **Audience:** A student who regularly listens to music while doing everyday activities and enjoys finding songs that fit their surroundings.
- **What we asked them to do:** Generate playlists for different cities, explore the recommendations, play songs, and save a playlist.
- **What we observed:** The app was straightforward to use, but its purpose was not immediately clear without an explanation. He also noticed that two cities could produce similar playlists because they shared the same day/night mood. He suggested adding location based music discovery.
- **Change made:** We added a clearer introduction to the homepage and created a separate **Sounds From Your Location** section to help users discover local artists.

### Participant 3 – Yarettzi

- **Audience:** A student who enjoys listening to different artists and genres and uses music throughout the day.
- **What we asked them to do:** Generate a playlist using a specific artist, explore the results, and save their playlist.
- **What we observed:** She wanted more information explaining how the website generates recommendations. She also had difficulty getting the app to recognize specific artists, including a Mexican singer and a popular American artist.
- **Change made:** We improved the homepage instructions and input labels to explain how users can enter a genre or artist. We also worked on making artist searches more accurate.

### Participant 4 – Kidon

- **Audience:** A student who enjoys listening to music and discovering songs that match their interests.
- **What we asked them to do:** Generate a playlist, explore the recommended songs, and identify features they would want to use.
- **What we observed:** He found the app relatively straightforward, and most recommendations matched the expected mood. However, a few songs did not fit the vibe as well as expected. He also suggested adding a way to discover more songs similar to a particular recommendation.
- **Change made:** We added a **More Like This** option to help users discover additional songs related to a recommendation.

### Overall Findings

Testing showed that users generally found Weather Tunes straightforward, but they wanted clearer instructions, more accurate artist and genre recommendations, and additional ways to discover music. Their feedback helped guide improvements to the homepage, location input, music search, and local artist discovery.

## 2. Run check: who outside your team ran it on their own computer from your README, where they got stuck, and what you fixed. The teaching team will run it the same way.

## 2. Tests: your 4+ checks with pass/fail; the pytest tests are in test_app.py