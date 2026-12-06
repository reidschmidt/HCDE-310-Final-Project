from catalog import MOODS


def _photo_for(cond, night, temp):
    """Background photo that shows the actual sky (not just the mood),
    e.g. an overcast night gets grey clouds, not stars."""
    if "thunder" in cond:
        return "storm"
    if "rain" in cond or "drizzle" in cond:
        return "rain-night" if night else "rain"
    if "snow" in cond:
        return "snow"
    if cond == "foggy":
        return "fog"
    if cond == "overcast":
        return "cloudy"
    if night:
        return "night"
    return "sunny" if temp >= 65 else "breezy"


def pick_mood(weather):
    """Weather dict -> mood dict (our own logic).

    Looks at the sky, the temperature AND day vs night, so two cities that
    are both dark right now still get different moods if one is rainy and
    warm and the other is clear and freezing."""
    cond = weather["condition"]
    night = not weather["is_day"]
    temp = weather["temp"]

    if "thunder" in cond:
        key = "storm"
    elif "rain" in cond or "drizzle" in cond:
        key = "rain_night" if night else "rain_day"
    elif "snow" in cond:
        key = "snow"
    elif cond == "foggy":
        key = "fog"
    elif night:
        key = "night_warm" if temp >= 70 else "night_cold" if temp < 40 else "night_mild"
    elif cond == "overcast":
        key = "overcast"
    elif temp >= 82:
        key = "hot"
    elif temp >= 65:
        key = "warm"
    elif temp >= 45:
        key = "cool"
    else:
        key = "cold"

    mood = dict(MOODS[key], key=key)
    mood["photo"] = _photo_for(cond, night, temp)
    time_of_day = "daytime" if weather["is_day"] else "nighttime"
    clock = f" ({weather['local_time']} local time)" if weather.get("local_time") else ""
    mood["why"] = (f"It's {temp}°F and {cond} in {weather['city'].split(',')[0]}, "
                   f"and it's {time_of_day} there{clock}. {mood['because']}")
    return mood
