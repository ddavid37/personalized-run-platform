import json
from datetime import date
from types import SimpleNamespace as NS

from app.quick_add import RUN_SCHEMA, parse_run_text

TODAY = date(2026, 12, 29)


class FakeClaude:
    """Pretends to be the Bedrock client: returns a canned JSON reply and records the request."""

    def __init__(self, reply: dict):
        self.reply = reply
        self.calls = []
        self.messages = self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return NS(stop_reason="end_turn", content=[NS(type="text", text=json.dumps(self.reply))])


FULL = {"date": "2026-12-29", "distance_km": 8, "duration_min": 45, "avg_hr": None, "rpe": 3, "notes": "Easy morning run"}


def test_returns_the_draft():
    out = parse_run_text(FakeClaude(FULL), "anthropic.claude-haiku-5-5", "ran 8k in 45 min this morning, easy", TODAY)
    assert out["draft"] == FULL
    assert out["missing"] == []


def test_uses_structured_output_and_the_right_model():
    claude = FakeClaude(FULL)
    parse_run_text(claude, "anthropic.claude-haiku-5-5", "ran 8k", TODAY)
    call = claude.calls[0]
    assert call["model"] == "anthropic.claude-haiku-5-5"
    assert call["output_config"]["format"] == {"type": "json_schema", "schema": RUN_SCHEMA}


def test_tells_claude_todays_date_and_wraps_the_text():
    claude = FakeClaude(FULL)
    parse_run_text(claude, "m", "yesterday 5k", TODAY)
    user_text = json.dumps(claude.calls[0]["messages"])
    assert "2026-12-29" in user_text
    assert "<runner_text>" in user_text and "yesterday 5k" in user_text


def test_lists_missing_required_fields():
    reply = {**FULL, "duration_min": None, "date": None}
    out = parse_run_text(FakeClaude(reply), "m", "did 8k", TODAY)
    assert out["missing"] == ["date", "duration_min"]
