"""7-day forecast from Open-Meteo (free, no key)."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request

URL = "https://api.open-meteo.com/v1/forecast"


def get_forecast(lat: float, lon: float, days: int = 7) -> list[dict]:
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max",
        "hourly": "temperature_2m,precipitation_probability",
        "forecast_days": days,
        "timezone": "auto",
    }
    with urllib.request.urlopen(f"{URL}?{urllib.parse.urlencode(params)}", timeout=10) as r:
        data = json.load(r)
    return summarize(data)


def summarize(data: dict) -> list[dict]:
    """Per day: temps, rain chance, wind, and the cool hours (06-09 / 18-21) for running."""
    daily = data["daily"]
    hourly = data.get("hourly", {})
    temp_by_hour = dict(zip(hourly.get("time", []), hourly.get("temperature_2m", [])))
    out = []
    for i, day in enumerate(daily["time"]):
        out.append(
            {
                "date": day,
                "temp_max_c": daily["temperature_2m_max"][i],
                "temp_min_c": daily["temperature_2m_min"][i],
                "rain_chance_pct": daily["precipitation_probability_max"][i],
                "wind_max_kmh": daily["wind_speed_10m_max"][i],
                "temp_7am_c": temp_by_hour.get(f"{day}T07:00"),
                "temp_7pm_c": temp_by_hour.get(f"{day}T19:00"),
            }
        )
    return out
