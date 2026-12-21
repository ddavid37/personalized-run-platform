import { useState } from "react";
import { useApp } from "../state/AppContext";
import CoachSteps from "./CoachSteps";

const STATUS = {
  ahead: ["Ahead of plan", "good"],
  on_track: ["On track", "good"],
  behind: ["A bit behind", "warn"],
  unrealistic: ["Goal needs a rethink", "bad"],
};

const WORKOUT = {
  easy: "Easy run",
  tempo: "Tempo",
  intervals: "Intervals",
  long: "Long run",
  rest: "Rest",
  cross: "Cross-training",
};

function dayName(iso) {
  return new Date(`${iso}T12:00:00`).toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" });
}

export default function PlanPanel() {
  const { state, actions } = useApp();
  const [note, setNote] = useState("");
  const { plan, planStatus, steps, blockedMessage, goal } = state;
  const working = planStatus === "working";

  return (
    <section className="card plan">
      <h2>This week&apos;s plan</h2>
      <form
        className="note"
        onSubmit={(e) => {
          e.preventDefault();
          actions.makePlan(note);
        }}
      >
        <textarea
          value={note}
          onChange={(e) => setNote(e.target.value)}
          placeholder="Anything this week? e.g. traveling Thursday, legs feel heavy, want a longer run on Friday"
          rows={2}
          maxLength={1000}
        />
        <button className="primary" disabled={working || !goal}>
          {working ? "Planning…" : plan ? "Re-plan my week" : "Plan my week"}
        </button>
      </form>

      {(working || steps.length > 0) && <CoachSteps steps={steps} working={working} />}

      {planStatus === "blocked" && (
        <div className="blocked" role="status">
          <strong>🛡️ Blocked by guardrail.</strong> {blockedMessage}
        </div>
      )}

      {plan && planStatus !== "blocked" && (
        <>
          <div className="plan-head">
            {STATUS[plan.on_track] && <span className={`badge ${STATUS[plan.on_track][1]}`}>{STATUS[plan.on_track][0]}</span>}
            <span className="muted">{plan.total_km} km this week</span>
          </div>
          <p>{plan.summary}</p>
          <ol className="days-list">
            {plan.days.map((d) => (
              <li key={d.date} className={`plan-day ${d.workout}`}>
                <div className="when">
                  <strong>{dayName(d.date)}</strong>
                  {d.time && <span className="muted small">{d.time}</span>}
                </div>
                <div className="what">
                  <strong>{WORKOUT[d.workout] || d.workout}</strong>
                  {d.distance_km > 0 && <span> · {d.distance_km} km</span>}
                  {d.target_pace && <span className="muted"> · {d.target_pace}</span>}
                  <div className="muted small">{d.why}</div>
                </div>
              </li>
            ))}
          </ol>
          {plan.adjustments?.length > 0 && (
            <details>
              <summary>Why this week looks like this</summary>
              <ul>
                {plan.adjustments.map((a) => (
                  <li key={a}>{a}</li>
                ))}
              </ul>
            </details>
          )}
        </>
      )}
    </section>
  );
}
