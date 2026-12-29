"""Write the data the static demo build uses: python -m app.export_demo"""
import json
import os

from .importers.plan_sheet import parse_plan_rows

HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, "..", "..", "web", "src", "api", "demoData.json")

if __name__ == "__main__":
    with open(os.path.join(HERE, "..", "data", "my_training.json"), encoding="utf-8") as f:
        snap = json.load(f)
    planned, runs = parse_plan_rows(snap["rows"])
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"goal": snap["goal"], "planned": planned, "runs": runs}, f, ensure_ascii=False, indent=1)
    print(f"Wrote {OUT}: {len(planned)} planned, {len(runs)} runs")
