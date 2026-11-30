# CC2 Prep: JL

**Function or route I picked:**
@app.route("/generate", methods=["POST"])
def generate():
    city = request.form.get("city", "").strip()
    genre = request.form.get("genre", "").strip()
    if not city:
        return render_template("index.html", error="Please type a city.")
    try:
        w = weather.get_weather(city)
        if w is None:
            return render_template("index.html", error=f"We couldn't find a city called '{city}'.")
        mood, term = playlist.pick_mood(w)
        songs = music.search_songs(term, genre)
        if not songs:
            return render_template("index.html", error="No songs found for that mood. Try a different genre.")
    except Exception:
        return render_template("index.html", error="One of our data sources isn't responding. Try again in a minute.")
    return render_template("playlist.html", w=w, mood=mood, songs=songs,
                           songs_json=json.dumps(songs), weather_json=json.dumps(w))

## 1. What it does
This code validates whether the city and genre that the user inputs are actually real and that the API's are able to grab data from whatever city/genre is given. It goes through the weather.py, mood creater, and music.py to grab the following mood and songs which will later display in playlist.html. If the city is empty or not found, or if the API fails, the user gets a helpful message.


## 2. What happens if...
- **The input is empty:** Will give a helpful message that says: "Please fill out this field"
- **An API fails:** Will give a helpful message that says: "We couldn't find a city called '...'. or "No songs found for that mood. Try a different genre."
- **The JSON file doesn't exist yet:** Will give a helpful message that says: "Nothing saved yet. Make a playlist."

## 3. One small change I could make by hand
Change the # of songs that show up, so the limit.


## 4. Commit where this code last changed
https://github.com/reidschmidt/HCDE-310-Final-Project/blob/main/HW6/cc2_prep_jl.md

## 5. HW5 problem
- **One problem the AI's app had (what went wrong and how I'd spot it next time):**
The API results are not checked to confirm that the artist name matches the search. What it got wrong: - AI suggested that the API may return broad search matches. This is a possible explanation for the random-name search issue, but I have not confirmed the exact API behavior.

- **Does our project have the same kind of problem? Where, or why not?**
Yes, in search_songs and music.py. The Itunes API matches the title words and doesn't verify the results. For example, "rainy day acoustic" would returns songs called "Rainy Day".
To fix this, I would curate artists based on moods, so if a mood were to be genereated by playlist.py, it would open up a list of artists that fit that particular mood and their songs. But can always be more specific by using more dictionaries and lists.
