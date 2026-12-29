# Architecture

## Request flow for "Plan my week"

1. The browser sends `POST /api/plan` with the runner's optional note.
2. **Input guardrail.** `ApplyGuardrail` (source `INPUT`) checks the note.
   - Prompt attack, denied topic or blocked PII: the request stops here and Claude is never called. The UI shows "Blocked by guardrail" with the reason.
   - Email or phone only: the guardrail masks them and the masked note continues.
3. **Claude tool loop.** Claude reads three read-only tools: `get_goal_and_progress`, `get_training_history` and `get_weather_forecast` (Open-Meteo). Tool results go back in one user message, so Claude can call them in parallel.
4. **Structured output.** Claude finishes by calling `submit_week_plan`, a `strict: true` tool whose JSON schema matches what the UI renders.
5. **Output guardrail.** The plan summary goes through `ApplyGuardrail` (source `OUTPUT`) before it is saved and shown.
6. The response includes `steps`, the list of guardrail checks and tool calls, which the UI shows as "How this plan was made".

## Design decisions

| Decision | Why |
|---|---|
| `ApplyGuardrail` as its own step, not inline with the model call | The same policy filters input and output, works with any model, and lets the app skip the model call when input is blocked (cheaper and safer). |
| Code-controlled tool loop (max 8 turns) | Predictable cost and easy to trace. |
| Deterministic stats in `stats.py` | The model reasons over numbers. It doesn't do arithmetic, so totals and paces are always correct. |
| Runner's note inside `<runner_note>` tags | Keeps user text clearly separated from instructions (prompt-injection hygiene, on top of the guardrail). |
| One Lambda serves the API and the static web app | One URL, nothing else to host. |
| Repository pattern (`JsonFileStore` / `DynamoStore`) | Local development needs no AWS. Production uses DynamoDB with the same interface. |
| Model ID as a stack parameter | Switch Sonnet/Haiku/Opus without code changes. |

## Code map

```
backend/app/
  coach.py        Claude tool loop + system prompt + tool schemas
  guardrail.py    ApplyGuardrail wrapper, readable reasons
  stats.py        weekly totals, pace, goal progress
  weather.py      Open-Meteo 7-day forecast
  store.py        JSON file store (local) / DynamoDB store (AWS)
  handler.py      routes + validation + Lambda entry point
  local_server.py local HTTP server for development
template.yaml     AWS SAM: guardrail, table, function + URL
web/              React client (see web-client.md)
```

## Next ideas

- Google Calendar or Strava import for runs and free time slots.
- A Bedrock Knowledge Base of training guides, so the coach cites its sources.
- Sign-in (Cognito) for real multi-user support.
- Evals: a fixed set of goals and histories, checked for safe weekly increases and rest-day rules.

## Quick add (plain language → run)

`POST /api/runs/parse {text}` → input guardrail → Claude Haiku on Bedrock with **structured outputs** (`output_config.format` = JSON schema in `quick_add.py`) → a draft run plus the list of missing fields. Nothing is saved until the runner presses Save in the quick-add bar (human in the loop).
