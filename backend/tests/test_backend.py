from datetime import date
from types import SimpleNamespace as NS

import pytest

from app import coach as coach_mod
from app import stats
from app.coach import Coach
from app.guardrail import Guardrail
from app.handler import BadRequest, validate_goal, validate_run
from app.store import JsonFileStore

TODAY = date(2026, 12, 21)
GOAL = {
    "title": "10K",
    "distance_km": 10,
    "target_time_min": 50,
    "target_date": "2027-03-05",
    "available_days": ["sun", "tue", "thu"],
    "preferred_time": "morning",
}
PLAN = {
    "summary": "Good week ahead.",
    "on_track": "on_track",
    "total_km": 20,
    "days": [{"date": "2026-12-22", "workout": "easy", "distance_km": 6, "target_pace": "5:45/km", "time": "07:00", "why": "cool morning"}],
    "adjustments": [],
}


def tool_use(name, input=None, id="t1"):
    return NS(type="tool_use", id=id, name=name, input=input or {})


class FakeClaude:
    """Returns scripted responses and records every request."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []
        self.messages = self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return self.responses.pop(0)


class FakeBedrock:
    def __init__(self, intervene_on=None, reasons=None):
        self.intervene_on = intervene_on
        self.reasons = reasons or {"topicPolicy": {"topics": [{"name": "MedicalDiagnosis", "action": "BLOCKED"}]}}
        self.seen = []

    def apply_guardrail(self, **kw):
        text = kw["content"][0]["text"]["text"]
        self.seen.append((kw["source"], text))
        if self.intervene_on and self.intervene_on in text:
            return {"action": "GUARDRAIL_INTERVENED", "outputs": [{"text": "Sorry, I can't help with that."}], "assessments": [self.reasons]}
        return {"action": "NONE", "outputs": [], "assessments": []}


@pytest.fixture
def store(tmp_path):
    s = JsonFileStore(str(tmp_path / "db.json"))
    s.put_goal("demo", GOAL)
    s.add_run("demo", validate_run({"date": "2026-12-19", "distance_km": 10, "duration_min": 55, "rpe": 6}))
    return s


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    monkeypatch.setattr(coach_mod.weather, "get_forecast", lambda lat, lon: [{"date": "2026-12-22", "temp_max_c": 20}])


def make_coach(store, claude, bedrock=None):
    g = Guardrail("gr-1" if bedrock else "", "1", "us-east-1", client=bedrock)
    return Coach(claude, "anthropic.claude-sonnet-5-5", store, g, NS(latitude=32, longitude=34))


def test_tool_loop_returns_and_saves_plan(store):
    claude = FakeClaude([
        NS(stop_reason="tool_use", content=[tool_use("get_goal_and_progress", id="a"), tool_use("get_training_history", id="b"), tool_use("get_weather_forecast", id="c")]),
        NS(stop_reason="tool_use", content=[tool_use("submit_week_plan", PLAN, id="d")]),
    ])
    out = make_coach(store, claude).plan_week("demo", today=TODAY)
    assert out["blocked"] is False
    assert out["plan"]["total_km"] == 20
    assert store.get_plan("demo")["summary"] == "Good week ahead."
    assert [s["label"] for s in out["steps"] if s["kind"] == "tool"] == ["Read your goal", "Read your recent runs", "Checked the weather", "Wrote the plan"]
    # tool results go back in ONE user message
    second = claude.calls[1]["messages"]
    assert len(second[2]["content"]) == 3
    assert claude.calls[0]["model"] == "anthropic.claude-sonnet-5-5"


def test_guardrail_blocks_before_claude_is_called(store):
    claude = FakeClaude([])
    bedrock = FakeBedrock(intervene_on="diagnose")
    out = make_coach(store, claude, bedrock).plan_week("demo", note="please diagnose my knee", today=TODAY)
    assert out["blocked"] is True
    assert claude.calls == []
    assert "Denied topic: MedicalDiagnosis" in out["steps"][0]["reasons"]


def test_guardrail_checks_input_and_output(store):
    claude = FakeClaude([NS(stop_reason="tool_use", content=[tool_use("submit_week_plan", PLAN)])])
    bedrock = FakeBedrock()
    make_coach(store, claude, bedrock).plan_week("demo", note="busy Thursday", today=TODAY)
    assert [s for s, _ in bedrock.seen] == ["INPUT", "OUTPUT"]


def test_pii_masking_does_not_block(store):
    claude = FakeClaude([NS(stop_reason="tool_use", content=[tool_use("submit_week_plan", PLAN)])])
    bedrock = FakeBedrock(intervene_on="050", reasons={"sensitiveInformationPolicy": {"piiEntities": [{"type": "PHONE", "action": "ANONYMIZED"}]}})
    out = make_coach(store, claude, bedrock).plan_week("demo", note="call me 050-1234567", today=TODAY)
    assert out["blocked"] is False


def test_weekly_summary_and_pace():
    runs = [validate_run({"date": "2026-12-15", "distance_km": 5, "duration_min": 25}), validate_run({"date": "2026-12-17", "distance_km": 5, "duration_min": 30})]
    week = stats.weekly_summary(runs, TODAY, weeks=2)[1]
    assert week["km"] == 10 and week["runs"] == 2 and week["avg_pace"] == "5:30/km"
    assert stats.goal_progress(GOAL, TODAY)["target_pace"] == "5:00/km"


def test_validation_errors():
    with pytest.raises(BadRequest):
        validate_goal({**GOAL, "available_days": []})
    with pytest.raises(BadRequest):
        validate_run({"date": "nope", "distance_km": 5, "duration_min": 20})


def test_weather_summary_picks_running_hours():
    from app.weather import summarize

    data = {
        "daily": {"time": ["2026-12-22"], "temperature_2m_max": [21], "temperature_2m_min": [12], "precipitation_probability_max": [10], "wind_speed_10m_max": [14]},
        "hourly": {"time": ["2026-12-22T07:00", "2026-12-22T19:00"], "temperature_2m": [13, 16]},
    }
    day = summarize(data)[0]
    assert day["temp_7am_c"] == 13 and day["temp_7pm_c"] == 16 and day["rain_chance_pct"] == 10


def test_planned_workouts_roundtrip_and_coach_tool(store):
    from app.handler import validate_planned

    planned = validate_planned([{"date": "2026-12-22", "time": "06:15", "workout": "intervals", "title": "5x1000", "source": "calendar"}, {"date": "2026-12-20", "workout": "weird"}])
    store.put_planned("demo", planned)
    assert [p["date"] for p in store.get_planned("demo")] == ["2026-12-20", "2026-12-22"]
    assert store.get_planned("demo")[0]["workout"] == "easy"  # unknown type falls back
    coach = make_coach(store, FakeClaude([]))
    coach.today = TODAY
    assert coach._run_tool("get_planned_workouts", "demo")["planned_next_14_days"][0]["title"] == "5x1000"
