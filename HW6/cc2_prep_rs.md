# CC2 Prep: RS

## 1. Function I chose and what it does

I chose the save() function in app.py.

The purpose of this function is to save a generated playlist when the user decides they want to keep it. It receives the playlist information from the form on the playlist page, converts the submitted JSON data into Python objects, and passes the information to the storage module. 

On our flow diagram, this happens near the end, after the generated playlist is displayed. I would point to the Save Playlist step and the following Save to JSON (playlists.json) step. The save() function connects these two parts of the flow. 

## 2. What happens if...

**The user submits the save form:** The playlist information is collected and passed to storage.py to be saved.

**The JSON file doesn't exist yet:** The load_playlists() function in storage.py returns an empty list if the file doesn't exist, allowing the first playlist to be saved.

**The submitted JSON is invalid:** json.loads() can raise an error because it cannot convert incorrectly formatted JSON into Python data. This could prevent the playlist from being saved.

## 3. One small change I could make by hand

I could add validation to make sure the playlist name isn't empty and that the songs list contains at least one song before saving. This would prevent incomplete playlists from being added to playlists.json.

## 4. Commit link where this code was last changed

https://github.com/reidschmidt/HCDE-310-Final-Project/blob/main/HW6/app.py

## 5. HW5 problem

The AI generated app returned artwork search results that were sometimes irrelevant to what the user searched for. I fixed this by adding relevance score filtering so the app could better prioritize artwork that actually matched the search. I would catch this next time by testing several different search terms and checking whether the returned results are actually relevant.

**Does our project have the same kind of problem? Where, or why not?**

Yes, our project has a similar potential issue in music.py. The iTunes API can return songs based on matching search terms without guaranteeing that every song fits the mood we are trying to create. For example, searching for "rainy day acoustic" could return songs with those words in their titles without necessarily matching the intended mood. To improve this, we could curate artists and songs for each mood using dictionaries and lists, then use those artists as more targeted search terms.