import { memo } from "react";
import { useApp } from "../state/AppContext";

function Bars({ weekly }) {
  const max = Math.max(1, ...weekly.map((w) => Math.max(w.km, w.planned_km || 0)));
  return (
    <div className="trend" role="img" aria-label={`Kilometers per week, ran of planned: ${[...weekly].reverse().map((w) => `${w.km} of ${w.planned_km ?? "?"}`).join(", ")}`}>
      {[...weekly].reverse().map((w, i, arr) => (
        <div className={`trend-col${i === arr.length - 1 ? " current" : ""}`} key={w.week_start}>
          <span className="trend-km">
            {w.km}
            {w.planned_km ? <small>/{w.planned_km}</small> : null}
          </span>
          <div className="trend-stack">
            {w.planned_km ? <div className="trend-plan" style={{ height: `${(w.planned_km / max) * 100}%` }} /> : null}
            <div className="trend-bar" style={{ height: `${(w.km / max) * 100}%` }} />
          </div>
          <span className="trend-label">
            {i === arr.length - 1 ? "This week" : new Date(`${w.week_start}T12:00:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short" })}
          </span>
        </div>
      ))}
    </div>
  );
}

const MemoBars = memo(Bars);

export default function WeeklyStats() {
  const { state } = useApp();
  const last = state.weekly[1];
  return (
    <section className="panel stats" aria-labelledby="trend-heading">
      <h2 id="trend-heading">Kilometers per week</h2>
      {state.weekly.some((w) => w.planned_km) && (
        <p className="legend muted small">
          <span className="key done" /> Ran <span className="key plan" /> Planned
        </p>
      )}
      <MemoBars weekly={state.weekly} />
      {last && (
        <p className="muted small">
          Last week: {last.runs} runs, longest {last.long_run_km} km{last.avg_pace ? `, average ${last.avg_pace}` : ""}
        </p>
      )}
    </section>
  );
}
