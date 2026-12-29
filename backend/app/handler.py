"""HTTP API + static web app, behind one AWS Lambda Function URL.

The same `route()` function serves AWS (via `lambda_handler`) and local
development (via `local_server.py`).
"""
from __future__ import annotations

import base64
import json
import mimetypes
import os
from datetime import date

from . import stats
from .config import settings
from .guardrail import Guardrail
from .store import DEMO_USER, make_store

STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]

_store = None
_coach = None
_client = None
_guardrail = None


def get_store():
    global _store
    if _store is None:
        _store = make_store(settings)
    return _store


def get_client():
    global _client
    if _client is None:
        from anthropic import AnthropicBedrockMantle

        _client = AnthropicBedrockMantle(aws_region=settings.aws_region)
    return _client


def get_guardrail():
    global _guardrail
    if _guardrail is None:
        _guardrail = Guardrail(settings.guardrail_id, settings.guardrail_version, settings.aws_region)
    return _guardrail


def get_coach():
    global _coach
    if _coach is None:
        from .coach import Coach

        _coach = Coach(get_client(), settings.model_id, get_store(), get_guardrail(), settings)
    return _coach


def quick_add(text: str) -> dict:
    """Plain language -> draft run. The guardrail checks the text first."""
    from .quick_add import parse_run_text

    g = get_guardrail().check(text, "INPUT")
    if g.intervened and not all(r.startswith("PII anonymized") for r in g.reasons):
        return {"blocked": True, "message": g.text, "draft": None, "missing": []}
    out = parse_run_text(get_client(), settings.quick_model_id, g.text, date.today())
    return {"blocked": False, **out}


class BadRequest(Exception):
    pass


def _num(body, key, required=True, lo=0.0, hi=1e6):
    v = body.get(key)
    if v in (None, ""):
        if required:
            raise BadRequest(f"'{key}' is required")
        return None
    try:
        v = float(v)
    except (TypeError, ValueError):
        raise BadRequest(f"'{key}' must be a number")
    if not lo <= v <= hi:
        raise BadRequest(f"'{key}' must be between {lo:g} and {hi:g}")
    return v


def _date(body, key):
    try:
        return date.fromisoformat(str(body.get(key))).isoformat()
    except ValueError:
        raise BadRequest(f"'{key}' must be a date (YYYY-MM-DD)")


def validate_goal(body: dict) -> dict:
    days = [d for d in body.get("available_days", []) if d in WEEKDAYS]
    if not days:
        raise BadRequest("Pick at least one day you can run")
    return {
        "name": str(body.get("name") or "")[:40],
        "title": str(body.get("title") or "My running goal")[:80],
        "distance_km": _num(body, "distance_km", lo=1, hi=100),
        "target_time_min": _num(body, "target_time_min", required=False, lo=1, hi=1000),
        "target_date": _date(body, "target_date"),
        "available_days": days,
        "preferred_time": body.get("preferred_time") if body.get("preferred_time") in ("morning", "evening", "any") else "any",
    }


WORKOUTS = {"easy", "tempo", "intervals", "long", "rest", "cross", "race"}


def validate_planned(items) -> list[dict]:
    """Workouts the runner already planned (e.g. from their calendar)."""
    if not isinstance(items, list) or len(items) > 200:
        raise BadRequest("'planned' must be a list of up to 200 workouts")
    out = []
    for it in items:
        workout = it.get("workout") if it.get("workout") in WORKOUTS else "easy"
        out.append(
            {
                "date": _date(it, "date"),
                "time": str(it.get("time") or "")[:5],
                "workout": workout,
                "title": str(it.get("title") or "")[:120],
                "distance_km": _num(it, "distance_km", required=False, lo=0, hi=200),
                "target_pace": str(it.get("target_pace") or "")[:10],
                "source": str(it.get("source") or "manual")[:20],
            }
        )
    return sorted(out, key=lambda x: (x["date"], x["time"]))


def validate_run(body: dict) -> dict:
    run = {
        "date": _date(body, "date"),
        "distance_km": _num(body, "distance_km", lo=0.1, hi=200),
        "duration_min": _num(body, "duration_min", lo=1, hi=1500),
        "avg_hr": _num(body, "avg_hr", required=False, lo=40, hi=230),
        "rpe": _num(body, "rpe", required=False, lo=1, hi=10),
        "notes": str(body.get("notes") or "")[:300],
    }
    run["pace"] = stats.pace_str(run["duration_min"] * 60 / run["distance_km"])
    return run


def route(method: str, path: str, body: dict, headers: dict) -> tuple[int, dict | list]:
    store = get_store()
    if path.startswith("/api/") and settings.access_code:
        if headers.get("x-access-code") != settings.access_code:
            return 401, {"error": "Wrong or missing access code"}
    try:
        if path == "/api/goal" and method == "GET":
            goal = store.get_goal(DEMO_USER)
            return 200, {"goal": goal, "progress": stats.goal_progress(goal)}
        if path == "/api/goal" and method == "PUT":
            goal = store.put_goal(DEMO_USER, validate_goal(body))
            return 200, {"goal": goal, "progress": stats.goal_progress(goal)}
        if path == "/api/runs" and method == "GET":
            runs = store.list_runs(DEMO_USER)
            weekly = stats.weekly_summary(runs, weeks=5, planned=store.get_planned(DEMO_USER))
            return 200, {"runs": runs, "weekly": weekly}
        if path == "/api/runs" and method == "POST":
            return 201, {"run": store.add_run(DEMO_USER, validate_run(body))}
        if path == "/api/runs/parse" and method == "POST":
            text = str(body.get("text") or "").strip()[:500]
            if not text:
                raise BadRequest("Write something about your run")
            return 200, quick_add(text)
        if path == "/api/planned" and method == "GET":
            return 200, {"planned": store.get_planned(DEMO_USER)}
        if path == "/api/planned" and method == "PUT":
            return 200, {"planned": store.put_planned(DEMO_USER, validate_planned(body.get("planned")))}
        if path == "/api/plan" and method == "GET":
            return 200, {"plan": store.get_plan(DEMO_USER)}
        if path == "/api/plan" and method == "POST":
            if not store.get_goal(DEMO_USER):
                raise BadRequest("Set a goal first")
            note = str(body.get("note") or "")[:1000]
            return 200, get_coach().plan_week(DEMO_USER, note)
    except BadRequest as e:
        return 400, {"error": str(e)}
    return 404, {"error": "Not found"}


def _static(path: str):
    rel = path.lstrip("/") or "index.html"
    full = os.path.normpath(os.path.join(STATIC_DIR, rel))
    if not full.startswith(STATIC_DIR) or not os.path.isfile(full):
        full = os.path.join(STATIC_DIR, "index.html")  # single-page app fallback
    if not os.path.isfile(full):
        return 404, "text/plain", b"Web app not built. Run `npm run build` in web/."
    with open(full, "rb") as f:
        return 200, mimetypes.guess_type(full)[0] or "application/octet-stream", f.read()


def lambda_handler(event, context):
    http = event.get("requestContext", {}).get("http", {})
    method = http.get("method", "GET")
    path = event.get("rawPath", "/")
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    if not path.startswith("/api/"):
        status, ctype, data = _static(path)
        return {
            "statusCode": status,
            "headers": {"content-type": ctype, "cache-control": "no-cache" if path in ("/", "/index.html") else "max-age=31536000"},
            "body": base64.b64encode(data).decode(),
            "isBase64Encoded": True,
        }
    raw = event.get("body") or ""
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode()
    try:
        body = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        return {"statusCode": 400, "body": json.dumps({"error": "Invalid JSON"})}
    status, payload = route(method, path, body, headers)
    return {
        "statusCode": status,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(payload, ensure_ascii=False),
    }
