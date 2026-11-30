# Matches weather with music mood.
def pick_mood(weather):
    """Weather dict -> (mood, search term for iTunes). Our own logic."""
    cond = weather["condition"]
    night = not weather["is_day"]
    if "rain" in cond or "drizzle" in cond or "thunder" in cond:
        if night:
            return "late-night rain", "lofi chill rain"
        return "cozy and moody", "rainy day acoustic"
    if "snow" in cond:
        return "quiet and wintry", "winter folk"
    if cond in ("foggy", "overcast"):
        return "mellow", "chill indie"
    if weather["temp"] >= 75:
        return "sunny and upbeat", "summer pop"
    if night:
        return "calm evening", "evening chill r&b"
    return "bright and easy", "feel good indie pop"
