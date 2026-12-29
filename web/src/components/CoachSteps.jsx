// What the coach did, in order: guardrail checks and the data it read.
export default function CoachSteps({ steps, working }) {
  return (
    <details className="steps" open={working}>
      <summary>{working ? "Your coach is working…" : "How this plan was made"}</summary>
      <ol>
        {steps.map((s, i) => (
          <li key={i} className={`${s.kind}${s.intervened ? " stopped" : ""}`}>
            <span className="dot" aria-hidden="true" />
            {s.label}
            {s.kind === "guardrail" && !s.checked && <span className="muted"> (guardrail off locally)</span>}
            {s.reasons?.length > 0 && <span className="muted"> · {s.reasons.join(", ")}</span>}
          </li>
        ))}
        {working && (
          <li className="pending">
            <span className="dot" aria-hidden="true" />
            Reading your goal, runs, plan and the weather
          </li>
        )}
      </ol>
    </details>
  );
}
