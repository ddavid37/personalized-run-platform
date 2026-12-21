import { useForm } from "../hooks/useForm";
import { useApp } from "../state/AppContext";

const today = () => new Date().toISOString().slice(0, 10);
const EMPTY = { date: today(), distance_km: "", duration_min: "", avg_hr: "", rpe: "5", notes: "" };

export default function RunLog() {
  const { state, actions } = useApp();
  const { values, onChange, reset } = useForm(EMPTY);

  const submit = async (e) => {
    e.preventDefault();
    if (await actions.addRun(values)) reset();
  };

  return (
    <section className="card runs">
      <h2>Log a run</h2>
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
            Avg HR
            <input name="avg_hr" type="number" min="40" max="230" value={values.avg_hr} onChange={onChange} placeholder="optional" />
          </label>
          <label>
            How hard (1-10)
            <input name="rpe" type="range" min="1" max="10" value={values.rpe} onChange={onChange} />
            <span className="small">{values.rpe}</span>
          </label>
        </div>
        <label>
          Notes
          <input name="notes" value={values.notes} onChange={onChange} placeholder="easy, felt great" />
        </label>
        <button className="primary" type="submit">
          Add run
        </button>
      </form>
      <ul className="run-list">
        {state.runs.slice(0, 8).map((r) => (
          <li key={r.id}>
            <span>{r.date.slice(5)}</span>
            <strong>{r.distance_km} km</strong>
            <span className="muted">{r.pace}</span>
            <span className="muted small">{r.notes}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
