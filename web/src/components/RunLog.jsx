import { useForm } from "../hooks/useForm";
import { useApp } from "../state/AppContext";

const today = () => new Date().toISOString().slice(0, 10);
const EMPTY = { date: today(), distance_km: "", duration_min: "", avg_hr: "", rpe: "5", notes: "" };

function Effort({ rpe }) {
  if (!rpe) return <span className="effort" />;
  return (
    <span className="effort" title={`Felt ${rpe}/10`} aria-label={`Felt ${rpe} out of 10`}>
      <span style={{ width: `${rpe * 10}%` }} />
    </span>
  );
}

export default function RunLog() {
  const { state, actions } = useApp();
  const { values, onChange, reset } = useForm(EMPTY);

  const submit = async (e) => {
    e.preventDefault();
    if (await actions.addRun(values)) reset();
  };

  return (
    <section className="panel runs" aria-labelledby="runs-heading">
      <h2 id="runs-heading">Recent runs</h2>
      {state.runs.length === 0 ? (
        <p className="muted">No runs yet. Type your last run in the bar at the top, or use the form below.</p>
      ) : (
        <ul className="run-list">
          {state.runs.slice(0, 7).map((r) => (
            <li key={r.id}>
              <span className="r-date">{new Date(`${r.date}T12:00:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short" })}</span>
              <span className="r-km">{r.distance_km} km</span>
              <span className="r-pace">{r.pace}</span>
              <Effort rpe={r.rpe} />
              <span className="r-notes">{r.notes}</span>
            </li>
          ))}
        </ul>
      )}
      <details className="log-form">
        <summary>Log a run with the form</summary>
        <form onSubmit={submit} className="form">
          <div className="row">
            <label>
              Date
              <input name="date" type="date" value={values.date} onChange={onChange} required />
            </label>
            <label>
              Km
              <input name="distance_km" type="number" step="0.1" min="0.1" value={values.distance_km} onChange={onChange} required />
            </label>
            <label>
              Minutes
              <input name="duration_min" type="number" min="1" value={values.duration_min} onChange={onChange} required />
            </label>
          </div>
          <div className="row">
            <label>
              Avg heart rate
              <input name="avg_hr" type="number" min="40" max="230" value={values.avg_hr} onChange={onChange} placeholder="optional" />
            </label>
            <label>
              How hard, 1-10: {values.rpe}
              <input name="rpe" type="range" min="1" max="10" value={values.rpe} onChange={onChange} />
            </label>
          </div>
          <label>
            Notes
            <input name="notes" value={values.notes} onChange={onChange} placeholder="Easy, felt great" />
          </label>
          <button className="primary" type="submit">
            Add run
          </button>
        </form>
      </details>
    </section>
  );
}
