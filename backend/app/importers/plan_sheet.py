"""Import the runner's own training sheet (Google Sheet "Plan" tab).

Columns: Week, Date, Workout, Plan km, Target pace, Workout details,
Done?, Actual km, Actual pace, Ankle 0-10, Notes

Every row becomes a planned workout. A row with a number in "Actual km"
also becomes a logged run (that's what actually happened, even if it
differs from the plan).

For now this reads a snapshot (data/my_training.json). A live sync through
the Google Sheets API is a good next step.
"""
from __future__ import annotations

import re
from datetime import date

COLS = ["week", "date", "workout", "plan_km", "target_pace", "details", "done", "actual_km", "actual_pace", "ankle", "notes"]


def _workout(name: str, details: str) -> str:
    n = name.lower()
    if "marathon" in n or "🏁" in name:
        return "race"
    if "long" in n:
        return "long"
    if "quality" in n or "interval" in n:
        return "intervals" if re.search(r"\d\s*[×x]\s*\d", details) and "tempo" not in details.lower() else "tempo"
    if "tempo" in n or "mp" in n.split() or "half test" in n:
        return "tempo"
    if "easy" in n:
        return "easy"
    if "bike" in n or "strength" in n:
        return "cross"
    if "rest" in n:
        return "rest"
    return "cross" if details else "rest"


def _date(text: str, season_start_year: int) -> str:
    """'Sat 28/11' -> '2026-11-28'. Months before August belong to the next year."""
    day, month = [int(x) for x in text.split()[-1].split("/")]
    year = season_start_year + (1 if month < 8 else 0)
    return date(year, month, day).isoformat()


def _float(text: str):
    try:
        return float(str(text).strip())
    except (TypeError, ValueError):
        return None


def _pace_min(text: str):
    m = re.fullmatch(r"\s*(\d{1,2}):(\d{2})\s*", str(text or ""))
    return int(m[1]) + int(m[2]) / 60 if m else None


def parse_plan_rows(rows: list[list[str]], season_start_year: int = 2026) -> tuple[list[dict], list[dict]]:
    """Return (planned_workouts, logged_runs)."""
    planned, runs = [], []
    for raw in rows[1:]:  # skip the header
        r = dict(zip(COLS, [str(c) for c in raw] + [""] * (len(COLS) - len(raw))))
        if not r["date"].strip():
            continue
        day = _date(r["date"], season_start_year)
        name = r["workout"].strip()
        details = r["details"].strip()
        planned.append(
            {
                "date": day,
                "time": "07:00" if name and "rest" not in name.lower() else "",
                "workout": _workout(name, details),
                "title": " · ".join(x for x in [name or "Strength / mobility", details] if x),
                "distance_km": _float(r["plan_km"]) if _workout(name, details) not in ("cross", "rest") else None,
                "target_pace": r["target_pace"].strip(),
                "source": "sheet",
            }
        )
        km = _float(r["actual_km"])
        if km:
            pace = _pace_min(r["actual_pace"])
            notes = r["notes"].strip() or details or name
            ankle = _float(r["ankle"])
            runs.append(
                {
                    "id": f"sheet-{day}",
                    "source_id": f"sheet-{day}",
                    "date": day,
                    "distance_km": km,
                    "duration_min": round(km * pace, 1) if pace else None,
                    "pace": f"{r['actual_pace'].strip()}/km" if pace else None,
                    "avg_hr": None,
                    "rpe": None,
                    "ankle_pain": ankle,
                    "notes": notes[:300],
                }
            )
    return planned, runs
