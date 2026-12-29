"""Import runs from a Strava bulk export (the activities.csv file).

YOUR TASK (Daniel): implement parse_activities_csv so that
backend/tests/test_strava_csv.py passes. Run it with:

    cd backend && ../.venv/bin/python -m pytest tests/test_strava_csv.py -q

Things to notice in the file (open tests/fixtures/strava_activities.csv):
- Two columns are both called "Distance" (one in km, one in meters).
- Times are in seconds. Dates look like "Dec 15, 2026, 5:58:12 AM".
- Not every activity is a run. Some cells are empty.
"""
from __future__ import annotations


def parse_activities_csv(path: str) -> list[dict]:
    """Return one dict per RUN, in the same shape the app already stores:

    {
        "source_id": "16123450001",   # Strava's Activity ID, as a string
        "date": "2026-12-15",          # ISO date
        "distance_km": 7.02,
        "duration_min": 40.0,          # moving time, in minutes, 1 decimal
        "avg_hr": 149.0 or None,
        "notes": "Easy promenade",     # the activity name
    }
    """
    raise NotImplementedError("Your turn!")
