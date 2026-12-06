"""Hand-picked data the recommendation logic draws from.

GENRES: for each genre, real artists from that genre, split into calmer
and more energetic ones. The weather mood decides which side we lean
towards, but every pick is still from the genre the user asked for.

MOODS: for each weather mood, artists whose sound fits it. Used when the
user doesn't give a music preference.

We only list artists here; the songs themselves always come live from
iTunes, so we never invent a song or a match.
"""

GENRES = {
    "grunge": {
        "label": "Grunge",
        "aliases": ["seattle sound", "90s grunge"],
        "calm": ["Alice in Chains", "Mad Season", "Temple of the Dog", "Screaming Trees", "Pearl Jam"],
        "energetic": ["Nirvana", "Soundgarden", "Pearl Jam", "Mudhoney", "Stone Temple Pilots", "Hole"],
    },
    "indie": {
        "label": "Indie",
        "aliases": ["indie rock", "indie folk"],
        "calm": ["Bon Iver", "Phoebe Bridgers", "The National", "Big Thief", "Fleet Foxes", "Sufjan Stevens"],
        "energetic": ["Arctic Monkeys", "The Strokes", "Vampire Weekend", "MGMT", "Phoenix", "Two Door Cinema Club"],
    },
    "indie pop": {
        "label": "Indie pop",
        "aliases": ["bedroom pop"],
        "calm": ["Clairo", "Men I Trust", "Beach House", "Gracie Abrams", "Lizzy McAlpine"],
        "energetic": ["Peach Pit", "Hippo Campus", "The 1975", "Wallows", "Still Woozy", "COIN"],
    },
    "pop": {
        "label": "Pop",
        "aliases": ["top 40", "pop music"],
        "calm": ["Billie Eilish", "Lorde", "Lana Del Rey", "Olivia Rodrigo", "Gracie Abrams"],
        "energetic": ["Dua Lipa", "Harry Styles", "Taylor Swift", "Sabrina Carpenter", "Bruno Mars", "Chappell Roan"],
    },
    "rock": {
        "label": "Rock",
        "aliases": ["rock music", "hard rock"],
        "calm": ["Radiohead", "Pink Floyd", "Fleetwood Mac", "Coldplay"],
        "energetic": ["Foo Fighters", "Queens of the Stone Age", "The Black Keys", "Red Hot Chili Peppers", "AC/DC"],
    },
    "classic rock": {
        "label": "Classic rock",
        "aliases": ["oldies", "70s rock"],
        "calm": ["Fleetwood Mac", "Pink Floyd", "Eagles", "Simon & Garfunkel"],
        "energetic": ["Led Zeppelin", "The Rolling Stones", "Queen", "The Who", "AC/DC"],
    },
    "alternative": {
        "label": "Alternative",
        "aliases": ["alt", "alt rock", "alternative rock"],
        "calm": ["Radiohead", "The Cure", "Cigarettes After Sex", "The Smiths", "Mazzy Star"],
        "energetic": ["Cage the Elephant", "The Killers", "Muse", "Twenty One Pilots", "Foo Fighters"],
    },
    "hip hop": {
        "label": "Hip-hop",
        "aliases": ["hip-hop", "hiphop", "rap", "hip hop/rap"],
        "calm": ["J. Cole", "Mac Miller", "Kid Cudi", "Isaiah Rashad", "Noname", "Smino"],
        "energetic": ["Kendrick Lamar", "Travis Scott", "Drake", "Megan Thee Stallion", "Tyler, The Creator", "Doechii"],
    },
    "r&b": {
        "label": "R&B",
        "aliases": ["rnb", "r and b", "r & b", "rhythm and blues"],
        "calm": ["SZA", "Frank Ocean", "Daniel Caesar", "Giveon", "H.E.R.", "Brent Faiyaz"],
        "energetic": ["The Weeknd", "Beyoncé", "Usher", "Kali Uchis", "Victoria Monét", "Tinashe"],
    },
    "soul": {
        "label": "Soul",
        "aliases": ["neo soul", "neo-soul", "motown"],
        "calm": ["Leon Bridges", "Bill Withers", "Al Green", "Sade"],
        "energetic": ["Aretha Franklin", "Otis Redding", "Stevie Wonder", "Sam Cooke"],
    },
    "jazz": {
        "label": "Jazz",
        "aliases": ["smooth jazz", "bebop"],
        "calm": ["Chet Baker", "Bill Evans", "Miles Davis", "John Coltrane", "Norah Jones"],
        "energetic": ["Louis Armstrong", "Ella Fitzgerald", "Kamasi Washington", "Duke Ellington", "Snarky Puppy"],
    },
    "lofi": {
        "label": "Lo-fi",
        "aliases": ["lo-fi", "lo fi", "lofi hip hop", "chillhop", "study music"],
        "calm": ["Nujabes", "Tomppabeats", "idealism", "Jinsang", "potsu"],
        "energetic": ["J Dilla", "Nujabes", "Knxwledge", "potsu"],
    },
    "classical": {
        "label": "Classical",
        "aliases": ["piano", "orchestral", "neoclassical"],
        "calm": ["Ludovico Einaudi", "Max Richter", "Ólafur Arnalds", "Yiruma"],
        "energetic": ["Hans Zimmer", "Ludovico Einaudi", "Max Richter", "Yo-Yo Ma"],
    },
    "country": {
        "label": "Country",
        "aliases": ["country music", "americana"],
        "calm": ["Chris Stapleton", "Zach Bryan", "Kacey Musgraves", "Tyler Childers", "Sturgill Simpson"],
        "energetic": ["Luke Combs", "Morgan Wallen", "Shaboozey", "Lainey Wilson", "Kane Brown"],
    },
    "folk": {
        "label": "Folk",
        "aliases": ["acoustic", "singer-songwriter", "singer songwriter"],
        "calm": ["Iron & Wine", "Fleet Foxes", "Bon Iver", "Nick Drake", "Gregory Alan Isakov"],
        "energetic": ["The Lumineers", "Mumford & Sons", "Of Monsters and Men", "Noah Kahan", "The Head and the Heart"],
    },
    "electronic": {
        "label": "Electronic",
        "aliases": ["edm", "electronica", "dance", "electro"],
        "calm": ["Bonobo", "Tycho", "ODESZA", "Four Tet", "Jon Hopkins"],
        "energetic": ["Fred again..", "Daft Punk", "Calvin Harris", "Disclosure", "Kaytranada", "Skrillex"],
    },
    "house": {
        "label": "House",
        "aliases": ["deep house", "tech house"],
        "calm": ["Lane 8", "Ben Böhmer", "RÜFÜS DU SOL", "Fred again.."],
        "energetic": ["Disclosure", "FISHER", "John Summit", "Chris Lake", "Dom Dolla"],
    },
    "metal": {
        "label": "Metal",
        "aliases": ["heavy metal", "metalcore"],
        "calm": ["Deftones", "Opeth", "Tool", "Chelsea Wolfe"],
        "energetic": ["Metallica", "Slipknot", "Iron Maiden", "Black Sabbath", "Gojira", "Megadeth"],
    },
    "punk": {
        "label": "Punk",
        "aliases": ["punk rock", "pop punk", "pop-punk"],
        "calm": ["The Clash", "The Menzingers", "Joyce Manor", "Bad Religion"],
        "energetic": ["Ramones", "Green Day", "blink-182", "Sex Pistols", "IDLES", "Bad Brains"],
    },
    "emo": {
        "label": "Emo",
        "aliases": ["midwest emo"],
        "calm": ["American Football", "Mineral", "The Hotelier", "Bright Eyes"],
        "energetic": ["My Chemical Romance", "Fall Out Boy", "Taking Back Sunday", "Jimmy Eat World", "Brand New"],
    },
    "latin": {
        "label": "Latin / reggaeton",
        "aliases": ["reggaeton", "urbano", "urbano latino", "latin pop", "pop latino"],
        "calm": ["Rauw Alejandro", "Kali Uchis", "Feid", "Mora"],
        "energetic": ["Bad Bunny", "J Balvin", "KAROL G", "Daddy Yankee", "Ozuna"],
    },
    "regional mexican": {
        "label": "Regional Mexican",
        "aliases": ["mexican", "musica mexicana", "regional mexicano", "corridos", "corridos tumbados",
                    "banda", "mariachi", "norteno", "ranchera"],
        "calm": ["Vicente Fernández", "Christian Nodal", "Carin León", "Ángela Aguilar"],
        "energetic": ["Peso Pluma", "Fuerza Regida", "Grupo Frontera", "Junior H", "Natanael Cano", "Banda MS de Sergio Lizárraga"],
    },
    "k-pop": {
        "label": "K-pop",
        "aliases": ["kpop", "k pop", "korean pop"],
        "calm": ["IU", "TAEYEON", "DEAN", "Crush"],
        "energetic": ["BTS", "BLACKPINK", "NewJeans", "Stray Kids", "TWICE", "SEVENTEEN"],
    },
    "blues": {
        "label": "Blues",
        "aliases": ["delta blues", "blues rock"],
        "calm": ["B.B. King", "John Lee Hooker", "Gary Clark Jr."],
        "energetic": ["Stevie Ray Vaughan", "Muddy Waters", "Buddy Guy", "The Black Keys"],
    },
    "funk": {
        "label": "Funk",
        "aliases": ["funky", "groove"],
        "calm": ["Khruangbin", "Thundercat", "Lettuce"],
        "energetic": ["Vulfpeck", "Parliament", "Earth, Wind & Fire", "Prince", "James Brown"],
    },
    "reggae": {
        "label": "Reggae",
        "aliases": ["dub", "roots reggae", "dancehall"],
        "calm": ["Bob Marley & The Wailers", "Stick Figure", "Rebelution", "Peter Tosh"],
        "energetic": ["Toots & The Maytals", "Sean Paul", "Damian Marley", "Steel Pulse"],
    },
    "afrobeats": {
        "label": "Afrobeats",
        "aliases": ["afrobeat", "afro beats", "afropop", "amapiano"],
        "calm": ["Tems", "Wizkid", "Burna Boy", "Rema"],
        "energetic": ["Burna Boy", "Davido", "Rema", "Tyla", "Asake", "Ayra Starr"],
    },
    "ambient": {
        "label": "Ambient",
        "aliases": ["chill", "chillout", "downtempo"],
        "calm": ["Brian Eno", "Hammock", "Stars of the Lid", "Ólafur Arnalds"],
        "energetic": ["Tycho", "Boards of Canada", "Jon Hopkins", "Bonobo"],
    },
    "shoegaze": {
        "label": "Shoegaze / dream pop",
        "aliases": ["dream pop", "dreampop", "dream-pop"],
        "calm": ["Slowdive", "Beach House", "Cocteau Twins", "Mazzy Star", "Cigarettes After Sex"],
        "energetic": ["My Bloody Valentine", "Ride", "DIIV", "Alvvays", "Wild Nothing"],
    },
    "disco": {
        "label": "Disco",
        "aliases": ["nu disco", "70s disco"],
        "calm": ["Bee Gees", "Jessie Ware", "Sister Sledge"],
        "energetic": ["Donna Summer", "Chic", "ABBA", "Earth, Wind & Fire", "Bee Gees"],
    },
    "bossa nova": {
        "label": "Bossa nova",
        "aliases": ["bossa", "brazilian", "mpb"],
        "calm": ["João Gilberto", "Antônio Carlos Jobim", "Astrud Gilberto", "Stan Getz"],
        "energetic": ["Sérgio Mendes", "Jorge Ben Jor", "Bebel Gilberto"],
    },
}

# iTunes gives every artist a "primaryGenreName". When the user enters an
# artist, this tells us which of our genres their related picks come from.
ITUNES_GENRE_TO_GENRE = {
    "hip-hop/rap": "hip hop", "rap": "hip hop", "hip-hop": "hip hop", "hip hop": "hip hop",
    "r&b/soul": "r&b", "contemporary r&b": "r&b", "r&b": "r&b", "soul": "soul", "neo-soul": "soul",
    "musica mexicana": "regional mexican", "regional mexicano": "regional mexican",
    "urbano latino": "latin", "latin": "latin", "pop latino": "latin", "latin urban": "latin",
    "reggaeton": "latin", "alternative": "alternative", "indie rock": "indie", "indie pop": "indie pop",
    "pop": "pop", "rock": "rock", "hard rock": "rock", "classic rock": "classic rock",
    "country": "country", "electronic": "electronic", "dance": "electronic", "house": "house",
    "jazz": "jazz", "classical": "classical", "metal": "metal", "heavy metal": "metal",
    "punk": "punk", "k-pop": "k-pop", "blues": "blues", "reggae": "reggae", "afrobeats": "afrobeats",
    "afro-beat": "afrobeats", "afro-pop": "afrobeats", "folk": "folk", "singer/songwriter": "folk",
    "funk": "funk", "ambient": "ambient", "disco": "disco", "bossa nova": "bossa nova",
    "lo-fi": "lofi", "grunge": "grunge", "emo": "emo",
}

# Weather moods. "energy" decides which half of a genre list we lean on.
# "tags" are MusicBrainz genre tags that suit the mood (used to rank
# local artists in the "Sounds From Your Location" section).
CALM_TAGS = ["folk", "indie", "ambient", "jazz", "dream pop", "singer-songwriter", "acoustic", "soul", "r&b", "shoegaze", "lo-fi"]
UPBEAT_TAGS = ["pop", "rock", "dance", "hip hop", "punk", "electronic", "funk", "house", "garage", "surf", "disco"]

MOODS = {
    "storm": {
        "name": "stormy and dramatic", "energy": "energetic", "theme": "storm",
        "because": "Thunder calls for big, dramatic songs with a lot of atmosphere.",
        "artists": ["Florence + The Machine", "Hozier", "Radiohead", "Muse", "Massive Attack", "Portishead", "Arctic Monkeys", "Woodkid"],
        "tags": ["alternative rock", "rock", "trip hop", "art rock", "metal"],
    },
    "rain_night": {
        "name": "late-night rain", "energy": "calm", "theme": "rain-night",
        "because": "Rain after dark suits slow, atmospheric songs.",
        "artists": ["Cigarettes After Sex", "Beach House", "The xx", "Frank Ocean", "Mazzy Star", "Rhye", "Daniel Caesar", "Bon Iver"],
        "tags": CALM_TAGS,
    },
    "rain_day": {
        "name": "cozy and moody", "energy": "calm", "theme": "rain",
        "because": "A rainy day is made for warm, soft and a little melancholy songs.",
        "artists": ["Bon Iver", "Phoebe Bridgers", "Novo Amor", "Iron & Wine", "Daughter", "The National", "Hozier", "Gregory Alan Isakov"],
        "tags": CALM_TAGS,
    },
    "snow": {
        "name": "quiet and wintry", "energy": "calm", "theme": "snow",
        "because": "Snow makes everything quieter, so the songs are hushed and spacious.",
        "artists": ["Sufjan Stevens", "Fleet Foxes", "Bon Iver", "Agnes Obel", "Sigur Rós", "The Paper Kites", "Novo Amor", "Ólafur Arnalds"],
        "tags": CALM_TAGS,
    },
    "fog": {
        "name": "dreamy and hazy", "energy": "calm", "theme": "fog",
        "because": "Fog blurs everything, so we went for hazy, dreamy guitars.",
        "artists": ["Beach House", "Slowdive", "Cocteau Twins", "Mazzy Star", "Cigarettes After Sex", "Wild Nothing", "Men I Trust"],
        "tags": ["dream pop", "shoegaze", "ambient", "indie"],
    },
    "overcast": {
        "name": "mellow", "energy": "calm", "theme": "cloudy",
        "because": "Grey skies suit easygoing, mellow songs.",
        "artists": ["The Paper Kites", "Khruangbin", "Men I Trust", "Mac DeMarco", "Clairo", "Still Woozy", "Rex Orange County", "Lizzy McAlpine"],
        "tags": CALM_TAGS,
    },
    "night_warm": {
        "name": "warm summer night", "energy": "energetic", "theme": "night",
        "because": "A warm night calls for smooth, late-night grooves.",
        "artists": ["The Weeknd", "Frank Ocean", "SZA", "Steve Lacy", "Kali Uchis", "Daniel Caesar", "Giveon", "Tame Impala"],
        "tags": ["r&b", "soul", "funk", "electronic", "hip hop"],
    },
    "night_cold": {
        "name": "cold and starry", "energy": "calm", "theme": "night",
        "because": "A cold, clear night suits quiet, reflective songs.",
        "artists": ["Phoebe Bridgers", "Novo Amor", "The xx", "Daughter", "James Blake", "Ólafur Arnalds", "London Grammar"],
        "tags": CALM_TAGS,
    },
    "night_mild": {
        "name": "calm evening", "energy": "calm", "theme": "night",
        "because": "A calm evening is the time for laid-back, groovy songs.",
        "artists": ["Khruangbin", "Men I Trust", "Rhye", "The xx", "Tom Misch", "FKJ", "Jordan Rakei", "Beach House"],
        "tags": ["soul", "r&b", "jazz", "funk", "indie", "dream pop"],
    },
    "hot": {
        "name": "hot and sunny", "energy": "energetic", "theme": "sunny",
        "because": "Heat and sunshine call for upbeat songs you can dance to.",
        "artists": ["Dua Lipa", "Bad Bunny", "Harry Styles", "Lizzo", "Bruno Mars", "Doja Cat", "Kygo", "Calvin Harris"],
        "tags": UPBEAT_TAGS,
    },
    "warm": {
        "name": "bright and easy", "energy": "energetic", "theme": "sunny",
        "because": "Warm, pleasant weather suits light, feel-good songs.",
        "artists": ["Vampire Weekend", "Jack Johnson", "Tame Impala", "Peach Pit", "Hippo Campus", "Rex Orange County", "Still Woozy", "Glass Animals"],
        "tags": UPBEAT_TAGS,
    },
    "cool": {
        "name": "fresh and breezy", "energy": "energetic", "theme": "breezy",
        "because": "Cool, fresh air suits bright, foot-tapping folk and indie.",
        "artists": ["The Lumineers", "Vance Joy", "Of Monsters and Men", "Hozier", "Noah Kahan", "The Head and the Heart", "Mumford & Sons", "Fleetwood Mac"],
        "tags": ["folk", "indie", "rock", "pop", "americana"],
    },
    "cold": {
        "name": "crisp and cold", "energy": "calm", "theme": "cold",
        "because": "Cold, clear days suit warm acoustic songs.",
        "artists": ["Fleet Foxes", "Gregory Alan Isakov", "The Paper Kites", "Iron & Wine", "Big Thief", "Novo Amor", "Sufjan Stevens", "The National"],
        "tags": CALM_TAGS,
    },
}


# Background photo for each weather theme, from Wikimedia Commons.
# CC BY / CC BY-SA licenses require crediting the photographer, so
# base.html shows these credits at the bottom of every page.
PHOTOS = {
    "sunny": {"file": "img/sunny.jpg", "artist": "Jmh2o", "license": "CC BY-SA 4.0",
               "source": "https://commons.wikimedia.org/wiki/File:Charleroi_-_clouds_at_sunset_-_01.jpg"},
    "breezy": {"file": "img/breezy.jpg", "artist": "W.carter", "license": "CC BY-SA 4.0",
               "source": "https://commons.wikimedia.org/wiki/File:Altocumulus_and_cumulus_over_G%C3%A5seberg.jpg"},
    "cloudy": {"file": "img/cloudy.jpg", "artist": "Dietmar Rabich", "license": "CC BY-SA 4.0",
               "source": "https://commons.wikimedia.org/wiki/File:Banff_National_Park_(AB,_Canada),_Bankhead,_Upper_Bankhead_--_2022_--_2318.jpg"},
    "rain": {"file": "img/rain.jpg", "artist": "Tony5875", "license": "CC BY-SA 4.0",
               "source": "https://commons.wikimedia.org/wiki/File:Rain_Droplets.jpg"},
    "rain-night": {"file": "img/rain-night.jpg", "artist": "迷惘的人生", "license": "CC BY-SA 2.0",
               "source": "https://commons.wikimedia.org/wiki/File:Christmas_lights_at_night_in_Chianti_Plaza_20221102b.jpg"},
    "night": {"file": "img/night.jpg", "artist": "Anil Öztas", "license": "CC BY 4.0",
               "source": "https://commons.wikimedia.org/wiki/File:Bischofswiesen_(DE),_Watzmann_--_2024_--_0048.jpg"},
    "snow": {"file": "img/snow.jpg", "artist": "George Chernilevsky", "license": "Public domain",
               "source": "https://commons.wikimedia.org/wiki/File:Birchwood_Slavnoe_2012_G1.jpg"},
    "fog": {"file": "img/fog.jpg", "artist": "George Chernilevsky", "license": "Public domain",
               "source": "https://commons.wikimedia.org/wiki/File:Desna_river_Vinn_meadow_2016_G9.jpg"},
    "storm": {"file": "img/storm.jpg", "artist": "Atef Ouni", "license": "CC BY-SA 4.0",
               "source": "https://commons.wikimedia.org/wiki/File:Coup_de_foudre_et_bateaux_amarr%C3%A9es_aux_cotes_de_la_Galite.jpg"},
}
PHOTOS["cold"] = PHOTOS["breezy"]  # cold, clear days use the same sky
