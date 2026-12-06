# Weather Tunes

Type a city and Weather Tunes checks the weather there right now, picks a mood from it, and builds a playlist of about 10 songs with 30-second previews. You can add a genre or an artist ("grunge", "J. Cole") to steer it. A separate "Sounds From Your Location" section lists artists from that city.

**APIs (all free, no keys needed):** Open-Meteo (geocoding and weather), MET Norway (backup weather if Open-Meteo is unavailable or over its limit), iTunes Search (songs and previews), MusicBrainz (where artists are from).

## Run it on your laptop

1. Clone the repo, then `cd` into the folder that holds `app.py`.
2. `python3 -m venv .venv` (Windows: `python -m venv .venv`)
3. `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
4. `pip install -r requirements.txt`
5. `python app.py`, then open http://127.0.0.1:5000

No `.env` file is needed. See [.env.example](.env.example) for one optional setting.

**If something goes wrong**
- *"iTunes is getting too many requests"*: iTunes allows about 20 requests a minute. Wait a minute and try again.
- *"MusicBrainz is busy"* in the location section: press **Try again**. The playlist above still works.
- Saved playlists are stored in `playlists.json` in this folder.

## Deploy it on PythonAnywhere

Every API this app uses is on PythonAnywhere's free-account [allowlist](https://www.pythonanywhere.com/whitelist/), so a free account works.

In the steps below, replace `yourname` with your PythonAnywhere username, and `weather-tunes` with the path to the folder holding `app.py` after you clone (for example `HCDE-310-Final-Project/P3`).

1. Make a free (Beginner) account at pythonanywhere.com. Your app will live at `yourname.pythonanywhere.com`.
2. **Consoles tab → Bash:** `git clone <your repo URL>`
3. **Same console:** `cd weather-tunes`, then `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -r requirements.txt`. Run `python3 --version` and note the version.
4. **Web tab → Add a new web app → Manual configuration**, and pick that same Python version (3.10 or newer).
5. On the Web tab, set **Source code** and **Working directory** to `/home/yourname/weather-tunes`, and **Virtualenv** to `/home/yourname/weather-tunes/.venv`.
6. Open the **WSGI configuration file** (link on the Web tab), delete what's there, and paste the contents of [pythonanywhere_wsgi.py](pythonanywhere_wsgi.py). Change the `path` line to your folder.
7. Click **Reload**, then open `yourname.pythonanywhere.com` and generate a playlist.

**Broken?** Open the **error log** on the Web tab and read it from the bottom up.
- `ModuleNotFoundError`: the virtualenv path in step 5 is wrong, or step 3's `pip install` didn't run inside the `.venv`.
- `ImportError: cannot import name 'app'`: the `path` in the WSGI file doesn't point to the folder holding `app.py`.
- A page that loads but always shows "service isn't responding": check the error log for a `403` or `ProxyError` (an API was blocked).
- *"The weather service has hit its request limit"*: both Open-Meteo and MET Norway refused. Free accounts share an IP address with other users, so wait a while and try again.

**Updating after you push changes:** in a Bash console, `cd weather-tunes`, then `git pull`, then click **Reload** on the Web tab.
