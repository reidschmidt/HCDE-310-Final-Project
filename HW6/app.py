import json
from flask import Flask, render_template, request, redirect, url_for
import weather
import music
import playlist
import storage

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html", error=None)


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


@app.route("/save", methods=["POST"])
def save():
    name = request.form.get("name", "").strip() or "My playlist"
    w = json.loads(request.form["weather"])
    songs = json.loads(request.form["songs"])
    mood = request.form.get("mood", "")
    storage.save_playlist(name, w, mood, songs)
    return redirect(url_for("saved"))


@app.route("/saved")
def saved():
    return render_template("saved.html", playlists=storage.load_playlists())


@app.route("/delete/<playlist_id>", methods=["POST"])
def delete(playlist_id):
    storage.delete_playlist(playlist_id)
    return redirect(url_for("saved"))


if __name__ == "__main__":
    app.run(debug=True)
