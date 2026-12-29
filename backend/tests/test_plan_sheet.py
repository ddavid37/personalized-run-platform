from app.importers.plan_sheet import parse_plan_rows

HEADER = ["Week", "Date", "Workout", "Plan km", "Target pace", "Workout details", "Done?", "Actual km", "Actual pace", "Ankle 0–10", "Notes"]
ROWS = [
    HEADER,
    ["1", "Fri 4/12", "Long Run", "14", "5:45", "All easy", "Yes", "14.63", "5:09", "0", "knees slightly pain"],
    ["2", "Thu 10/12", "Rest", "", "", "", "", "Strength "],
    ["5", "Tue 29/12", "Quality Run", "11", "4:08", "4×1600m @4:05–4:10, 2 min jog"],
    ["6", "Tue 5/1", "Quality Run", "12", "4:28", "3×3 km tempo @4:25–4:30"],
    ["13", "Fri 26/2", "🏁 Marathon", "42.2", "4:52", "Tel Aviv Marathon 07:00"],
]


def test_planned_workouts_and_years():
    planned, _ = parse_plan_rows(ROWS)
    assert [p["date"] for p in planned] == ["2026-12-04", "2026-12-10", "2026-12-29", "2027-01-05", "2027-02-26"]
    assert [p["workout"] for p in planned] == ["long", "rest", "intervals", "tempo", "race"]
    assert planned[2]["distance_km"] == 11 and planned[2]["target_pace"] == "4:08"


def test_actual_runs_only_with_a_number():
    _, runs = parse_plan_rows(ROWS)
    assert len(runs) == 1  # "Strength" in Actual km is not a run
    run = runs[0]
    assert run["distance_km"] == 14.63
    assert run["pace"] == "5:09/km"
    assert run["duration_min"] == round(14.63 * (5 + 9 / 60), 1)
    assert run["ankle_pain"] == 0 and run["notes"] == "knees slightly pain"
