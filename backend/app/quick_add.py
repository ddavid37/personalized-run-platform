"""Quick add: turn a plain-language note into a run.

  "ran 8k this morning in 45 min, felt easy"  ->  {date, distance_km, duration_min, ...}

The app never saves the result directly: the web client shows it as a
preview and the runner presses Save (human in the loop).

YOUR TASK (Daniel): implement parse_run_text so backend/tests/test_quick_add.py
passes. Run it with:

    cd backend && ../.venv/bin/python -m pytest tests/test_quick_add.py -q

Hints:
- Use client.messages.create(...) with structured outputs:
  output_config={"format": {"type": "json_schema", "schema": RUN_SCHEMA}}
  The reply's first text block is then guaranteed to be JSON that matches RUN_SCHEMA.
- Claude can't know today's date. Put it in the user message so "yesterday"
  and "this morning" work.
- Wrap the runner's text in <runner_text> tags, like coach.py does with the note.
- "missing" = the names of the REQUIRED run fields (date, distance_km,
  duration_min) that came back as null, so the UI can ask for them.
"""
from __future__ import annotations

from datetime import date

SYSTEM_PROMPT = """You turn a runner's short note about a run they did into structured data.
Rules:
- Only fill a field if the note says it or it clearly follows (e.g. "this morning" = today).
  Otherwise use null. Never guess distance or time.
- Convert units: miles to km (1 mi = 1.609 km), "1:05" or "an hour and 5" to 65 minutes.
- rpe is how hard it felt, 1 (very easy) to 10 (all out): easy ~3, steady ~5, hard ~8.
- notes: a short title for the run in the runner's own words (keep Hebrew as Hebrew).
- If the text is not about a run at all, return every field as null."""

RUN_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["date", "distance_km", "duration_min", "avg_hr", "rpe", "notes"],
    "properties": {
        "date": {"type": ["string", "null"], "description": "YYYY-MM-DD"},
        "distance_km": {"type": ["number", "null"]},
        "duration_min": {"type": ["number", "null"]},
        "avg_hr": {"type": ["number", "null"]},
        "rpe": {"type": ["integer", "null"]},
        "notes": {"type": ["string", "null"]},
    },
}

REQUIRED_FIELDS = ["date", "distance_km", "duration_min"]


def parse_run_text(client, model_id: str, text: str, today: date) -> dict:
    """Return {"draft": <dict matching RUN_SCHEMA>, "missing": [<required fields that are null>]}."""
    raise NotImplementedError("Your turn!")
