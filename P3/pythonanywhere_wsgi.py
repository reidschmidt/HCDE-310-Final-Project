# Paste this into PythonAnywhere's WSGI configuration file (Web tab).
# This file isn't used when you run the app on your laptop.
import os
import sys

# The folder on PythonAnywhere that holds app.py. Change yourname and the folder name.
path = "/home/yourname/weather-tunes"
if path not in sys.path:
    sys.path.insert(0, path)

# Optional: MusicBrainz is less likely to slow the app down if it can contact you.
# os.environ["MUSICBRAINZ_CONTACT"] = "an email or URL"

from app import app as application  # the web server looks for "application"
