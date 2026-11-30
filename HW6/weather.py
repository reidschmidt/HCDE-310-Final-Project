import requests

# Neither Open-Meteo endpoint requires an API key.
# HTTP errors and connection problems are raised here and handled by app.py.
def get_json(base_url, params):
    """Every API call goes through here. Raises if the site is down or
    returns an error status, so app.py can show a friendly message."""
    response = requests.get(base_url, params=params, timeout=20)
    response.raise_for_status()
    return response.json()


# Open-Meteo returns a number, so we translate it to words
WEATHER_CODES = {
    0: "clear", 1: "mostly clear", 2: "partly cloudy", 3: "overcast",
    45: "foggy", 48: "foggy", 51: "drizzle", 53: "drizzle", 55: "drizzle",
    61: "rain", 63: "rain", 65: "heavy rain", 71: "snow", 73: "snow",
    75: "heavy snow", 80: "rain showers", 81: "rain showers",
    82: "heavy rain showers", 95: "thunderstorm", 96: "thunderstorm",
    99: "thunderstorm",
}

# Converts a city name into geographic coordinates.
def find_city(city):
    """City name -> dict with name/lat/lon, or None if not found."""
    data = get_json("https://geocoding-api.open-meteo.com/v1/search",
                    {"name": city, "count": 1})
    results = data.get("results")  # key is missing when nothing matches
    if not results:
        return None
    place = results[0]
    label = place["name"] + (", " + place["admin1"] if place.get("admin1") else "")
    return {"name": label, "lat": place["latitude"], "lon": place["longitude"]}

# Retrieves current weather and organizes the response.
def get_weather(city):
    """City name -> weather dict, or None if the city isn't found.
    Raises on network errors; app.py catches those."""
    place = find_city(city)
    if place is None:
        return None
    data = get_json("https://api.open-meteo.com/v1/forecast", {
        "latitude": place["lat"],
        "longitude": place["lon"],
        "current": "temperature_2m,precipitation,weather_code,is_day",
        "temperature_unit": "fahrenheit",
    })
    current = data["current"]
    return {
        "city": place["name"],
        "temp": current["temperature_2m"],
        "precipitation": current["precipitation"],
        "condition": WEATHER_CODES.get(current["weather_code"], "unknown"),
        "is_day": current["is_day"] == 1,
    }
