import os

from app.importers.strava_csv import parse_activities_csv

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "strava_activities.csv")


def test_keeps_only_runs():
    runs = parse_activities_csv(FIXTURE)
    assert all(r["source_id"] != "16123450002" for r in runs)  # the ride is gone


def test_first_run_fields():
    first = parse_activities_csv(FIXTURE)[0]
    assert first == {
        "source_id": "16123450001",
        "date": "2026-12-15",
        "distance_km": 7.02,
        "duration_min": 40.0,
        "avg_hr": 149.0,
        "notes": "Easy promenade",
    }


def test_missing_heart_rate_is_none_and_hebrew_survives():
    long_run = [r for r in parse_activities_csv(FIXTURE) if r["source_id"] == "16123450004"][0]
    assert long_run["avg_hr"] is None
    assert long_run["notes"] == "ריצה ארוכה בפארק הירקון"
    assert long_run["distance_km"] == 11.05


# The duplicate row (same Activity ID twice) is on purpose: dedupe is task 2.
