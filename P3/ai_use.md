# AI Use (HW6)

We used Claude Code (in VS Code) to build the first version of the Flask app, starting from our P2 plan in the team repo. It wrote app.py, weather.py, music.py, playlist.py, storage.py, the templates and style.css. It also drafted progress.md and this file.

## AI Use Card

- **Where it was used:** writing the app code listed above, applying our P2 feedback to it, removing YouTube, and explaining how the code works (for example, what `pick_mood` in playlist.py does).
- **What we checked:** we ran the app with `python app.py` against the live APIs. We tried a real city (Seattle), a fake city (`asdfgh`), saving a playlist, and reloading `/saved` after restarting the app.
- **What we changed or rejected:**
  - The first version used YouTube embeds to play songs. We had it removed completely, because we don't need music videos and YouTube only allows 100 searches a day. Songs now play with iTunes' 30-second preview, which needs no key.
  - Following our P2 feedback, we had it switch from `urllib`/`ssl`/`certifi` to `requests`.
- **What it got wrong or we're unsure about:**
  - iTunes matches words in song titles, not moods. "rainy day acoustic" returns songs called "Rainy Day", and "summer pop" returns songs called "Summer Pop". The code doesn't check that the results actually fit the mood.
  - The genre/artist box is just added to the search text. Nothing checks that the songs are by that artist or in that genre.
- **What we learned:** how the app is split up. `app.py` runs the flow, weather.py gets the weather, `pick_mood` turns it into a mood and a search term, and music.py gets the songs. We also learned that an API returning results doesn't mean they're the right results. A possible fix is a dictionary of hand-picked artists for each mood, searched with iTunes' artist search.

## Prompts we used to build the app (Nov 27, 2026)

1. Pasted the HW6 assignment and linked our P2 folder on GitHub so it could build the app from our plan.
2. Pasted our teacher's P2 feedback so it could apply the fixes (for example, switching to `requests`).
3. Asked how to test the app.
4. Asked for help when the page wouldn't load (`ERR_CONNECTION_REFUSED`). The server wasn't running, and we had typed `python app.p` instead of `python app.py`.
5. "can we remove youtube completely, i dont think we need the music video"
6. Asked what `pick_mood` in playlist.py does.

Comments in the code explain, in plain words, where data comes in (`get_json`, `find_city`), the main logic (`pick_mood`), and how errors are handled (the try/except in `generate`, and `load_playlists`).

## P3: changes after user testing (Dec 2026)

We used Claude Code to build the app itself (above) and again for P3, to make the changes our user testing pointed to. We ran 4 user tests, wrote up what testers found, turned that into 5 prompts, and gave those prompts to Claude Code. The P3 code is in the `P3/` folder of our repo.

- **Location:** testers had trouble because the app guessed the wrong city. You can now type a city with its state or country ("Port Angeles, WA", "Budapest, Hungary"). The app shows the place it found and suggests others with the same name. Weather comes from that place's coordinates.
- **Song recommendations:** testers got songs that didn't match their genre or artist, and searches for a Mexican singer and a popular American artist failed. Now an artist search returns songs by that artist, and a genre uses real artists from that genre (for example Nirvana and Soundgarden for grunge). The weather only decides between calmer and more upbeat picks. If nothing matches, the app says so instead of filling the list with random songs. Each playlist explains why its songs were chosen.
- **Preview player:** one song kept playing when another started. Now only one preview plays at a time, each song has play/pause, and songs without a preview say so.
- **Sounds From Your Location:** a new section, suggested by a tester, shows artists from your city using MusicBrainz data.
- **Homepage:** testers didn't know what the site did or that it makes a playlist. We added a short explanation, clearer labels and examples, a "Generate My Playlist" button and clearer error messages.
- **Deployment:** it wrote a README with setup and PythonAnywhere steps, and a WSGI file.
- **Backup weather:** after deploying, the live site kept saying the weather service wasn't responding. Free PythonAnywhere accounts share an IP address, so Open-Meteo's per-IP limit could be used up by other users. We used AI to add MET Norway (api.met.no) as a backup weather source, log the real error, and add tests for it.

We also used AI to change the look of the app: the layout, colors, fonts and weather background photos (from Wikimedia Commons, credited on each page).

**What we checked:** we ran the app against the live APIs with our testers' cases (Tacoma vs. Budapest, grunge, J. Cole, a Mexican singer, a misspelled artist), played previews to check that only one plays at a time, and looked at the pages on desktop and phone sizes.

**What it got wrong at first:** the location section matched some artists by name only. A Budapest rock band was matched to a different artist with the same name, and "Paris, TX" showed artists from Paris, France. These were fixed by also checking genre and the exact MusicBrainz area.

## Chat log: building the app with Claude Code (Nov 27, 2026)

These are our messages and Claude's replies, copied from the Claude Code session. Long pasted text is noted in brackets.

**Me:** [Pasted the HW6 assignment instructions]

**Claude:** I'll start by looking at what's already in the HW6 folder.

**Claude:** The HW6 folder is empty. It has no app code, no P2 plan, no team repo and no git history. Most of this assignment depends on your real project, so I can't build it from here.

**What I can't do for you**
- **The working flow.** I don't know what your app is, which APIs it calls, or what your P2 data model says.
- **The recording or screenshots.** You have to capture those from your running app.
- **The flow diagram.** The assignment says to draw it by hand with no AI.
- **`cc2_prep_<initials>.md`.** It's meant to be written by you, with AI off, and its commit link and HW5 findings are yours.

**What I can do once you give me the project**
- Check that your repo has a working `requirements.txt` and `.env.example`.
- Add `json.load` and `json.dump` saving, using the load → change → save pattern with an empty list if the file is missing.
- Help debug the end-to-end flow.
- Draft the `progress.md` skeleton and the `ai_use.md` template.

**What I need from you**
1. The folder or repo that holds your project. This folder is empty, so it may be somewhere else. Open it in this workspace or give me the path.
2. A one-sentence description of your core flow. A copy of your P2 data model, section 5, would help too.

Once I have those, I'll start with the JSON save and load step. It's the part most likely to be missing.


**Me:** heres the git with evrerything you need to know: https://github.com/reidschmidt/HCDE-310-Final-Project/tree/main/P2

**Claude:** The repo only has API test scripts, so there's no app yet. I'm building the Flask app in this HW6 folder, starting with the flow "enter a city → weather → mood → songs → save playlist".

**Claude:** Nothing was written because the shell command failed to parse, so I'll write the files with the Write tool.

**Claude:** Now I'll test the whole flow with Flask's test client, using live APIs.

**Claude:** I built a working Flask app for your P2 plan in `c:\Users\lowjay00\Desktop\HW6`. I tested it with Flask's test client against the live APIs, but I haven't run it in a browser or committed or pushed anything.

**What works**
- **Flow:** You type a city on the home page. The app looks up the city, gets the weather from Open-Meteo, and picks a mood. It then pulls matching songs from iTunes and shows them. Songs play in a YouTube embed if you have a key, otherwise in an iTunes preview player.
- **Saved data:** "Save playlist" writes to `playlists.json`. `/saved` reads it back and can delete playlists. In my test, saving one playlist made it appear on `/saved`. I haven't tested restarting the app.
- **Errors:** An empty city, an unknown city, no songs found, or an API failure all show a message on the home page instead of crashing. A missing or damaged JSON file starts as an empty list.
- **Setup files:** `requirements.txt` and `.env.example` are included. The example holds only `YOUTUBE_API_KEY`, which is optional.

**Still for you to do**
- Copy this folder into your team repo as `HW6/`, then commit and push.
- Run the app with `python app.py` and record the flow (under 1 minute) or take 3–4 screenshots. Link them in `progress.md`.
- Draw the flow diagram by hand, without AI. The notes in `progress.md` list the boxes and arrows to include.
- Fill in the TODOs in `progress.md`. Those are the design decision (I suggested one), your tester names and dates, and checking the P3 list against the rubric. I couldn't see the rubric, so I didn't check it.
- Edit `ai_use.md` so the five points describe what really happened.
- Write your own `cc2_prep_<initials>.md`, including the HW5 part. That one is meant to be written with AI off.

The P2 "User" and "Favorites" nouns aren't built yet, so I listed them under what's left for P3. Each page load also spends up to 8 of your 100 daily YouTube searches, which is another P3 item.


**Me:** teacher comments from p2: [Pasted our teacher's P2 feedback]

**Claude:** I'll apply the feedback that fits this checkpoint. That means switching to `requests` and `load_dotenv`, caching YouTube lookups, and updating `progress.md`.

**Claude:** Next I'll rerun the flow and, as the teacher suggested, test iTunes on a few moods.

**Claude:** I applied the parts of the P2 feedback that fit this checkpoint. I reran the flow after the changes. The Seattle playlist and the invalid-city error still work, but I didn't retest saving.

**Code changes**
- **`requests` and `load_dotenv`:** The code now uses both instead of `urllib`, `ssl` and `certifi`, as the teacher suggested. `requirements.txt` is updated.
- **YouTube cache:** Looked-up songs are saved in `youtube_cache.json`, so repeat songs don't use the 100-searches-a-day quota. I couldn't test this because I have no key here. Without a key, songs fall back to the iTunes preview, which is what ran.

**iTunes mood test**
The teacher was right. "rainy day acoustic" returned songs titled "Rainy Day". "summer pop" returned songs titled "Summer Pop". Only "chill indie" returned songs you might actually want to hear.

**`progress.md` updates**
- A "Fixes from P2 feedback" section.
- The P3 list is now split into must-have, should-have and nice-to-have.
- A risks table where each risk has an early test.
- A note that no names or logins are collected, which answers the user-data comment.
- Tester rows with placeholders for who they are, how you'll reach them, and a date before Dec 7.

**Not addressed here**
These need your design decisions, so I left them for P3. Most of them also apply to your P2 doc.
- Separate tables and mockups for each of the 3 actions.
- Whether a user-chosen mood replaces the weather mood or blends with it.
- Deciding between Last.fm and YouTube playlist search.
- The "dinex.html" typo and the Last.fm mention in your P2 depth item.


**Me:** how to test the app. Also give me baby set lists of things i need to do to complete assignment, and also how to share to my partner

**Claude:** ## Test the app

1. Open a terminal in the HW6 folder. Install the packages: `pip install -r requirements.txt`
2. Optional, for YouTube videos: copy `.env.example` to `.env` and put your YouTube key after `YOUTUBE_API_KEY=`. Without a key, songs show a 30-second iTunes preview player instead.
3. Run `python app.py`, then open http://127.0.0.1:5000 in your browser.
4. Check these:
   - Type `Seattle` and click Generate. You should see the weather and 8 songs.
   - Type `asdfgh`. You should see a red error message.
   - Click Save playlist. You should land on the Saved page and see it there.
   - Press Ctrl+C in the terminal, run `python app.py` again, and open `/saved`. Your playlist should still be there.
   - Click Delete. It should disappear.

**Your to-do list**

**Do together**
1. Run the app and make sure the test above works.
2. Record a screen recording under 1 minute (Windows: Win+Shift+S, or Win+Alt+R in Xbox Game Bar), or take 3–4 screenshots. Put them in the HW6 folder.
3. Draw the flow diagram on paper, with no AI. Take a photo and put it in the HW6 folder.
4. Open `progress.md` and fill in every `TODO`:
   - the diagram link
   - the recording link
   - one design decision, in your own words
   - tester names and dates (before Dec 7)
   - a check of the P3 rubric against the list
5. Open `ai_use.md` and fix it so it's true and in your words.
6. Add `.env` to what you check before pushing. It's already in your `.gitignore`, so the key won't upload.

**Each partner, with AI off** (`cc2_prep_<initials>.md`)
1. Pick one function or route, for example `generate` in `app.py`. Write what it does in 2–3 sentences and where it sits on the diagram.
2. Write what happens if the input is empty, the API fails, or the JSON file is missing.
3. Describe one small change you'd make by hand, and which lines you'd touch.
4. Paste the link to the commit where that code last changed.
5. From your HW5 `findings.md`, write one problem the AI's app had and how you'd spot it next time. Say whether your project has the same problem.

**Share with your partner**

1. Copy everything in this HW6 folder into a new `HW6` folder inside your cloned team repo (`HCDE-310-Final-Project`). Don't copy `.env`.
2. In a terminal in the repo folder, run:
   ```
   git pull
   git add HW6
   git commit -m "HW6: working flow, progress and AI use"
   git push
   ```
3. Tell your partner to run `git pull`, copy `.env.example` to `.env` and add their own key, then follow the test steps above.
4. For submission, go to the repo on GitHub and open your latest commit. Copy its URL. One partner pastes that link into Canvas.

Don't submit until the diagram, recording and `cc2_prep` files are in the repo. Each partner commits their own `cc2_prep` file.


**Me:** Failed to Load Page
ERR_CONNECTION_REFUSED (-102)
URL: http://127.0.0.1:5000/ im getting thios

**Claude:** That error means nothing is listening on port 5000, so the server either isn't running or crashed on startup. I'll start it here to check that it runs.

**Claude:** The app starts fine here and serves on http://127.0.0.1:5000, so the problem is on your side. These are the likely causes:

1. **The server isn't running.** The page only loads while `python app.py` is running in a terminal. Start it, wait for the line `Running on http://127.0.0.1:5000`, and leave that terminal open. Then reload the page. If you press Ctrl+C or close the terminal, the page stops loading.
2. **A crash on startup.** Look at the terminal for a red error. If it says `ModuleNotFoundError`, run `pip install -r requirements.txt` and try again.
3. **Wrong folder.** Run `python app.py` from inside the HW6 folder, where `app.py` is. In VS Code, right-click `app.py`, choose "Open in Integrated Terminal", then run it.
4. **`python` not found.** Try `py app.py` instead.

If it still fails, paste what the terminal prints after you run `python app.py` and I'll find the cause.


**Me:** PS C:\Users\lowjay00\Desktop\HW6> python app.p
C:\Users\lowjay00\AppData\Local\Microsoft\WindowsApps\python.exe: can't open file 'C:\\Users\\lowjay00\\Desktop\\HW6\\app.p': [Errno 2] No such file or directory

**Claude:** That's a typo. You typed `app.p`, and the file is `app.py`. Run this:

```
python app.py
```

Wait for `Running on http://127.0.0.1:5000`, leave that terminal open, then reload the page in your browser.


**Me:** can we remove youtube completely, i dont thinkw e need the music video

**Claude:** Yes. The iTunes 30-second preview already works as the player. I'll remove the YouTube code, cache and key.

**Claude:** The assignment requires a `.env.example`, so I'll put it back with a note that no keys are needed now. Then I'll update `progress.md`.

**Claude:** YouTube is fully removed. I ran Seattle again and got 8 songs, each with a preview player, and no YouTube code is left on the page. Saving a playlist still works.

**What changed**
- `music.py` now only calls iTunes. The YouTube search and cache code is deleted.
- `app.py` no longer touches a cache.
- `playlist.html` shows the 30-second preview player. If a song has no preview, it shows "No preview available".
- `requirements.txt` now lists only `Flask` and `requests`.
- `.env.example` no longer lists a YouTube key. It's a comment saying no keys are needed. I kept the file because the assignment requires it.
- `progress.md` no longer mentions YouTube. The risks table now covers the iTunes rate limit and a preview link that stops working.

**One thing to know**
My cleanup after the test deleted `playlists.json`. It held 2 playlists you saved while trying the app, plus my test one, so your saved list is empty now. They were only test playlists, and saving again recreates the file.

You can stop using `.env` for now. If you pushed `youtube_test.py` in P2, it still uses the key, but the app doesn't need it.


**Me:** so waht does playlist.py mood do?

**Claude:** `playlist.py` has one function, `pick_mood(weather)`. It takes the weather package `w` and returns two things:
- **`mood`** is a label shown to the user, like "cozy and moody".
- **`term`** is a search phrase sent to iTunes, like "rainy day acoustic".

It's a chain of if-checks, top to bottom. The first rule that matches wins:

| If the weather is... | mood | term |
|---|---|---|
| rain, drizzle or thunder, at night | late-night rain | lofi chill rain |
| rain, drizzle or thunder, in the day | cozy and moody | rainy day acoustic |
| snow | quiet and wintry | winter folk |
| foggy or overcast | mellow | chill indie |
| 75°F or warmer | sunny and upbeat | summer pop |
| anything else, at night | calm evening | evening chill r&b |
| anything else, in the day | bright and easy | feel good indie pop |

**Example:** Seattle is 45°F, "clear", and it's daytime. It's not rain, snow, fog or overcast, and it's not 75°F or warmer. It's also not night. So the last rule matches. The mood is "bright and easy", and iTunes gets searched for "feel good indie pop".

**Why it matters:**
- This is your "many lenses" depth item. Weather condition, temperature and time of day each change the result.
- It's the only part that's purely your own logic and not an API call, so expect CC2 questions about it.
- It's also the weak spot the teacher flagged. iTunes matches words in song titles, so the `term` doesn't truly find songs that match the mood.

**A small change you could make by hand:** add a rule such as "temperature below 40°F gives 'bundled up'". You'd add an `if` block in `pick_mood` before the final lines. That would also make a good `cc2_prep` example.
