import json

import requests
from flask import Flask, render_template, request, redirect, url_for

import local_music
import music
import playlist
import storage
import weather
from catalog import PHOTOS

app = Flask(__name__)


@app.context_processor
def background_photos():
    """Lets every template pick a weather photo (and show its credit)."""
    return {"photos": PHOTOS}


def home_with_error(error, city="", genre="", suggestions=None):
    return render_template("index.html", error=error, city=city, genre=genre,
                           suggestions=suggestions or [])


@app.route("/")
def home():
    return render_template("index.html", error=None, city="", genre="", suggestions=[])


@app.route("/generate", methods=["GET", "POST"])
def generate():
    # GET too, so "Shuffle", "More like this" and "Did you mean" can be plain links
    city = request.values.get("city", "").strip()
    genre = request.values.get("genre", "").strip()
    if request.method == "GET" and not request.args:
        return redirect(url_for("home"))
    if not city:
        return home_with_error("Please tell us where you're listening, for example \"Seattle, WA, USA\".",
                               city, genre)
    try:
        place = weather.find_place(city)
        w = weather.get_weather(place)
        mood = playlist.pick_mood(w)
        result = music.build_playlist(mood, genre)
    except weather.LocationError as e:
        return home_with_error(str(e), city, genre, e.suggestions)
    except music.MusicServiceBusy:
        return home_with_error("iTunes is getting too many requests from us right now. "
                               "Wait about a minute, then try again.", city, genre)
    except requests.HTTPError as e:
        # log the real cause so it shows up in PythonAnywhere's error log
        app.logger.exception("API error while generating a playlist")
        if e.response is not None and e.response.status_code == 429:
            return home_with_error("The weather service has hit its request limit for our server. "
                                   "Please try again later.", city, genre)
        return home_with_error("The weather or music service isn't responding right now. "
                               "Try again in a minute.", city, genre)
    except (requests.RequestException, KeyError, ValueError):
        app.logger.exception("API error while generating a playlist")
        return home_with_error("The weather or music service isn't responding right now. "
                               "Check your internet connection and try again in a minute.", city, genre)
    if not result["songs"]:
        return home_with_error("We couldn't find songs with previews for that. Try a different artist "
                               "or genre, or leave the music box empty to let the weather decide.", city, genre)
    return render_template("playlist.html", w=w, place=place, mood=mood, result=result,
                           songs=result["songs"], city=city, genre=genre,
                           songs_json=json.dumps(result["songs"]), weather_json=json.dumps(w))


@app.route("/local-sounds")
def local_sounds():
    """Loaded by the playlist page after it appears, so the main playlist
    never waits on (or breaks because of) MusicBrainz."""
    place = {
        "name": request.args.get("name", ""),
        "region": request.args.get("region", ""),
        "county": request.args.get("county", ""),
        "country": request.args.get("country", ""),
        "is_primary": request.args.get("primary") == "1",
    }
    if not place["name"]:
        return "", 204
    try:
        local = local_music.find_local_artists(place, request.args.get("mood", ""),
                                               request.args.get("genre_key") or None)
    except Exception:  # never let this section break the page
        app.logger.exception("Local artists lookup failed")
        local = None
    return render_template("_local.html", local=local, place=place)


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
