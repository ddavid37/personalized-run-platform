"""Deterministic training stats. The model reads these numbers; it never computes them."""
from __future__ import annotations

from datetime import date, timedelta


def pace_str(seconds_per_km: float | None) -> str | None:
    if not seconds_per_km:
        return None
    m, s = divmod(round(seconds_per_km), 60)
    return f"{m}:{s:02d}/km"


def weekly_summary(runs: list[dict], today: date | None = None, weeks: int = 4, planned: list[dict] | None = None) -> list[dict]:
    """Totals for the last `weeks` weeks, newest first. Weeks start on Sunday (Israeli week).

    With `planned`, each week also gets the planned km, so the app can show plan vs actual.
    """
    today = today or date.today()
    sunday = today - timedelta(days=(today.weekday() + 1) % 7)
    out = []
    for w in range(weeks):
        start = sunday - timedelta(weeks=w)
        end = start + timedelta(days=7)
        week_runs = [r for r in runs if start.isoformat() <= r["date"] < end.isoformat()]
        km = sum(float(r.get("distance_km") or 0) for r in week_runs)
        plan_km = sum(
            float(p.get("distance_km") or 0) for p in (planned or []) if start.isoformat() <= p["date"] < end.isoformat()
        )
        timed = [r for r in week_runs if r.get("duration_min")]
        minutes = sum(float(r["duration_min"]) for r in timed)
        timed_km = sum(float(r.get("distance_km") or 0) for r in timed)
        hrs = [float(r["avg_hr"]) for r in week_runs if r.get("avg_hr")]
        out.append(
            {
                "week_start": start.isoformat(),
                "runs": len(week_runs),
                "km": round(km, 1),
                "minutes": round(minutes),
                "avg_pace": pace_str(minutes * 60 / timed_km) if timed_km else None,
                "avg_hr": round(sum(hrs) / len(hrs)) if hrs else None,
                "long_run_km": max((float(r.get("distance_km") or 0) for r in week_runs), default=0),
                "planned_km": round(plan_km, 1) if planned is not None else None,
            }
        )
    return out


def goal_progress(goal: dict | None, today: date | None = None) -> dict | None:
    if not goal:
        return None
    today = today or date.today()
    target = date.fromisoformat(goal["target_date"])
    days_left = (target - today).days
    info = {"days_left": days_left, "weeks_left": round(days_left / 7, 1)}
    if goal.get("target_time_min") and goal.get("distance_km"):
        info["target_pace"] = pace_str(goal["target_time_min"] * 60 / goal["distance_km"])
    return info
