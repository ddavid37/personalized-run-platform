"""Load a demo goal and sample runs: python -m app.seed"""
import json
import os

from .handler import get_store, validate_goal, validate_run
from .store import DEMO_USER

HERE = os.path.dirname(__file__)

if __name__ == "__main__":
    store = get_store()
    store.put_goal(
        DEMO_USER,
        validate_goal(
            {
                "title": "10K under 50 minutes",
                "distance_km": 10,
                "target_time_min": 50,
                "target_date": "2027-03-05",
                "available_days": ["sun", "tue", "thu", "fri"],
                "preferred_time": "morning",
            }
        ),
    )
    with open(os.path.join(HERE, "..", "data", "sample_runs.json"), encoding="utf-8") as f:
        for r in json.load(f):
            store.add_run(DEMO_USER, validate_run(r))
    print("Seeded demo goal and runs.")
