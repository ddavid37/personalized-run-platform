"""Load data into the store: python -m app.seed

If data/my_training.json exists (a snapshot of your own training sheet), your
goal, plan and logged runs come from it. Otherwise demo data is loaded.
"""
import json
import os

from .handler import get_store, validate_goal, validate_planned, validate_run
from .importers.plan_sheet import parse_plan_rows
from .store import DEMO_USER

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "data")


def seed_from_sheet(store, path):
    with open(path, encoding="utf-8") as f:
        snap = json.load(f)
    planned, runs = parse_plan_rows(snap["rows"])
    store.put_goal(DEMO_USER, validate_goal(snap["goal"]))
    store.put_planned(DEMO_USER, validate_planned(planned))
    existing = {r.get("source_id") for r in store.list_runs(DEMO_USER)}
    added = 0
    for r in runs:
        if r["source_id"] not in existing:  # re-running the import never duplicates runs
            store.add_run(DEMO_USER, r)
            added += 1
    print(f"Loaded your sheet: {len(planned)} planned workouts, {added} new runs ({len(runs) - added} already there).")


def seed_demo(store):
    store.put_goal(
        DEMO_USER,
        validate_goal(
            {
                "name": "Runner",
                "title": "10K under 50 minutes",
                "distance_km": 10,
                "target_time_min": 50,
                "target_date": "2027-03-05",
                "available_days": ["sun", "tue", "thu", "fri"],
                "preferred_time": "morning",
            }
        ),
    )
    with open(os.path.join(DATA, "sample_runs.json"), encoding="utf-8") as f:
        for r in json.load(f):
            store.add_run(DEMO_USER, validate_run(r))
    print("Seeded demo goal and runs.")


if __name__ == "__main__":
    sheet = os.path.join(DATA, "my_training.json")
    if os.path.exists(sheet):
        seed_from_sheet(get_store(), sheet)
    else:
        seed_demo(get_store())
