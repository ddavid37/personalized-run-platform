"""The coach: Claude on Amazon Bedrock plans the runner's week with tools.

Flow (code-controlled tool loop):
  1. Guardrail checks the runner's note (prompt filtering).
  2. Claude calls read-only tools for the goal, training history and weather.
  3. Claude submits the plan through a strict-schema tool, so the app always
     gets valid JSON it can render.
  4. Guardrail checks the plan's text before it is shown.
All numbers (weekly km, pace, days left) come from deterministic code in
stats.py; the model reasons over them but never calculates them.
"""
from __future__ import annotations

import json
from datetime import date

from . import stats, weather
from .guardrail import Guardrail
from .store import Store

MAX_TURNS = 8

SYSTEM_PROMPT = """You are a running coach inside a goal-setting app. The runner sets one goal \
(for example "10 km in under 50 minutes by March 1") and you plan the next 7 days so they \
reach it safely.

How to plan:
- Always call the tools first: the goal and progress, the training history, the runner's own \
planned workouts, and the weather. Base every number on tool results, never guess.
- The runner's own planned workouts come first. Keep their key sessions (intervals, long run) \
on the days they chose, unless weather or fatigue says otherwise, and explain any move.
- Only use the days the runner said they are available, at their preferred time of day.
- Build up gradually: weekly distance at most about 10% above the recent average. If recent \
weeks were missed or felt hard, hold or reduce the load instead.
- Most running is easy. At most two quality sessions (tempo or intervals) a week, one long run, \
and never two hard days in a row.
- Weather: avoid running in the heat of the day (above ~28°C) or when rain chance is above 60%; \
move the session or switch it to a treadmill or cross-training day, and say why.
- Close to the goal date (the last 7-10 days), taper.
- If the goal looks unrealistic for the time left, say so kindly and suggest a better target.
- You are not a doctor. If the runner mentions pain or injury, plan rest or easy cross-training \
and tell them to see a physiotherapist.

Finish by calling submit_week_plan exactly once. Keep the summary short and encouraging, \
written for a runner, not an engineer."""

TOOLS = [
    {
        "name": "get_goal_and_progress",
        "description": "The runner's goal (distance, target time, target date, available days, "
        "preferred time) plus days left and the target pace.",
        "input_schema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "get_training_history",
        "description": "Weekly totals for the last 4 weeks (km, runs, average pace, average heart "
        "rate, long run) and the 10 most recent runs with how they felt (RPE 1-10).",
        "input_schema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "get_planned_workouts",
        "description": "Workouts the runner already planned themselves (from their calendar), past and "
        "upcoming. Respect them: keep their key sessions and build the rest of the week around them.",
        "input_schema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "get_weather_forecast",
        "description": "7-day forecast for the runner's city: max/min temperature, rain chance, "
        "wind, and the temperature at 7:00 and 19:00.",
        "input_schema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "submit_week_plan",
        "description": "Submit the final 7-day plan. Call once, after reading the other tools.",
        "strict": True,
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["summary", "on_track", "total_km", "days", "adjustments"],
            "properties": {
                "summary": {"type": "string", "description": "2-3 short sentences for the runner."},
                "on_track": {
                    "type": "string",
                    "enum": ["ahead", "on_track", "behind", "unrealistic"],
                },
                "total_km": {"type": "number"},
                "days": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": [
                            "date",
                            "workout",
                            "distance_km",
                            "target_pace",
                            "time",
                            "why",
                        ],
                        "properties": {
                            "date": {"type": "string", "description": "YYYY-MM-DD"},
                            "workout": {
                                "type": "string",
                                "enum": ["easy", "tempo", "intervals", "long", "rest", "cross", "race"],
                            },
                            "distance_km": {"type": "number"},
                            "target_pace": {"type": "string", "description": "e.g. 5:40/km, or empty"},
                            "time": {"type": "string", "description": "e.g. 07:00, or empty"},
                            "why": {"type": "string", "description": "One short reason."},
                        },
                    },
                },
                "adjustments": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "What changed versus a standard week and why (missed runs, weather, fatigue).",
                },
            },
        },
    },
]


class Coach:
    def __init__(self, client, model_id: str, store: Store, guardrail: Guardrail, settings):
        self.client = client
        self.model_id = model_id
        self.store = store
        self.guardrail = guardrail
        self.settings = settings

    # ---- tools (deterministic, read-only) ----
    def _run_tool(self, name: str, user: str):
        if name == "get_goal_and_progress":
            goal = self.store.get_goal(user)
            return {"goal": goal, "progress": stats.goal_progress(goal, self.today)}
        if name == "get_training_history":
            runs = self.store.list_runs(user)
            weekly = stats.weekly_summary(runs, self.today, planned=self.store.get_planned(user))
            return {"weekly": weekly, "recent_runs": runs[:10]}
        if name == "get_planned_workouts":
            upcoming = [p for p in self.store.get_planned(user) if p["date"] >= (self.today.isoformat())]
            return {"planned_next_14_days": upcoming[:14]}
        if name == "get_weather_forecast":
            return {"forecast": weather.get_forecast(self.settings.latitude, self.settings.longitude)}
        raise ValueError(f"Unknown tool {name}")

    def plan_week(self, user: str, note: str = "", today: date | None = None) -> dict:
        self.today = today or date.today()
        steps: list[dict] = []

        # 1. Prompt filtering on the way in.
        g_in = self.guardrail.check(note, "INPUT")
        steps.append({"kind": "guardrail", "label": "Checked your note", **g_in.to_dict()})
        if g_in.intervened and not _only_masked(g_in):
            return {"blocked": True, "message": g_in.text, "steps": steps, "plan": None}
        note = g_in.text  # may have PII masked

        user_text = f"Today is {self.today.isoformat()} ({self.today.strftime('%A')}). Plan my next 7 days."
        if note.strip():
            user_text += f"\n\nMy note for this week:\n<runner_note>\n{note.strip()}\n</runner_note>"
        messages = [{"role": "user", "content": user_text}]

        plan = None
        for _ in range(MAX_TURNS):
            resp = self.client.messages.create(
                model=self.model_id,
                max_tokens=16000,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                output_config={"effort": "medium"},
                messages=messages,
            )
            if resp.stop_reason == "refusal":
                return {"blocked": True, "message": "The coach could not answer that request.", "steps": steps, "plan": None}
            messages.append({"role": "assistant", "content": resp.content})
            tool_uses = [b for b in resp.content if b.type == "tool_use"]
            if not tool_uses:
                break
            results = []
            for tu in tool_uses:
                if tu.name == "submit_week_plan":
                    plan = tu.input
                    steps.append({"kind": "tool", "label": "Wrote the plan", "tool": tu.name})
                    results.append({"type": "tool_result", "tool_use_id": tu.id, "content": "saved"})
                    continue
                try:
                    out = self._run_tool(tu.name, user)
                    steps.append({"kind": "tool", "label": _LABELS.get(tu.name, tu.name), "tool": tu.name})
                    results.append({"type": "tool_result", "tool_use_id": tu.id, "content": json.dumps(out, ensure_ascii=False)})
                except Exception as e:  # tool failure goes back to the model, not the user
                    steps.append({"kind": "tool", "label": f"{tu.name} failed", "tool": tu.name, "error": str(e)})
                    results.append({"type": "tool_result", "tool_use_id": tu.id, "content": str(e), "is_error": True})
            messages.append({"role": "user", "content": results})
            if plan is not None:
                break

        if plan is None:
            raise RuntimeError("The coach did not return a plan.")

        # 4. Filter the output text too.
        g_out = self.guardrail.check(plan["summary"], "OUTPUT")
        steps.append({"kind": "guardrail", "label": "Checked the coach's reply", **g_out.to_dict()})
        if g_out.intervened:
            plan["summary"] = g_out.text

        saved = {"created": self.today.isoformat(), "note": note, **plan}
        self.store.put_plan(user, saved)
        return {"blocked": False, "plan": saved, "steps": steps}


_LABELS = {
    "get_goal_and_progress": "Read your goal",
    "get_training_history": "Read your recent runs",
    "get_planned_workouts": "Read your own plan",
    "get_weather_forecast": "Checked the weather",
}


def _only_masked(result) -> bool:
    """PII masking alone should not block the request: the masked text goes on."""
    return bool(result.reasons) and all(r.startswith("PII anonymized") for r in result.reasons)
