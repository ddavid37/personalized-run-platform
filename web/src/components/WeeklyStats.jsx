import { memo } from "react";
import { useApp } from "../state/AppContext";

function Bars({ weekly }) {
  const max = Math.max(1, ...weekly.map((w) => w.km));
  // Oldest week on the left.
  return (
    <div className="bars" role="img" aria-label="Kilometers per week">
      {[...weekly].reverse().map((w) => (
        <div className="bar-col" key={w.week_start}>
          <div className="bar" style={{ height: `${(w.km / max) * 100}%` }} title={`${w.km} km`} />
          <span className="small">{w.km}</span>
          <span className="muted small">{w.week_start.slice(5)}</span>
        </div>
      ))}
    </div>
  );
}

const MemoBars = memo(Bars);

export default function WeeklyStats() {
  const { state } = useApp();
  const thisWeek = state.weekly[0];
  return (
    <section className="card stats">
      <h2>Last 4 weeks</h2>
      <MemoBars weekly={state.weekly} />
      {thisWeek && (
        <p className="muted small">
          This week: {thisWeek.runs} runs · {thisWeek.km} km{thisWeek.avg_pace ? ` · ${thisWeek.avg_pace}` : ""}
        </p>
      )}
    </section>
  );
}
