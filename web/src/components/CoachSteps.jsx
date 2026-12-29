// Shows what the coach did: guardrail checks and tool calls, in order.
export default function CoachSteps({ steps, working }) {
  return (
    <ul className="steps" aria-label="How this plan was made">
      {steps.map((s, i) => (
        <li key={i} className={s.kind}>
          {s.kind === "guardrail" ? (s.intervened ? "🛡️" : "✅") : "🔧"} {s.label}
          {s.kind === "guardrail" && !s.checked && <span className="muted small"> (guardrail off locally)</span>}
          {s.reasons?.length > 0 && <span className="muted small"> · {s.reasons.join(", ")}</span>}
        </li>
      ))}
      {working && <li className="pending">⏳ Coach is reading your goal, runs and the weather…</li>}
    </ul>
  );
}
