import { useState } from "react";
import { useForm } from "../hooks/useForm";
import { useApp } from "../state/AppContext";

export const DAYS = [
  ["sun", "Sun"],
  ["mon", "Mon"],
  ["tue", "Tue"],
  ["wed", "Wed"],
  ["thu", "Thu"],
  ["fri", "Fri"],
  ["sat", "Sat"],
];

const EMPTY = {
  title: "",
  distance_km: "10",
  target_time_min: "",
  target_date: "",
  preferred_time: "morning",
};

export default function GoalCard() {
  const { state, actions } = useApp();
  const { goal, progress } = state;
  const [editing, setEditing] = useState(!goal);
  const [days, setDays] = useState(goal?.available_days || ["sun", "tue", "thu"]);
  const { values, onChange } = useForm(goal ? { ...EMPTY, ...goal } : EMPTY);

  const toggleDay = (d) => setDays((cur) => (cur.includes(d) ? cur.filter((x) => x !== d) : [...cur, d]));

  const submit = async (e) => {
    e.preventDefault();
    const ok = await actions.saveGoal({ ...values, available_days: days });
    if (ok) setEditing(false);
  };

  if (!editing && goal) {
    return (
      <section className="card goal">
        <h2>Your goal</h2>
        <p className="goal-title">{goal.title}</p>
        <div className="chips">
          <span className="chip">{goal.distance_km} km</span>
          {goal.target_time_min && <span className="chip">under {goal.target_time_min} min</span>}
          {progress?.target_pace && <span className="chip">pace {progress.target_pace}</span>}
          <span className="chip strong">{progress?.days_left} days left</span>
        </div>
        <p className="muted small">
          Runs on {goal.available_days.join(", ")} · {goal.preferred_time}
        </p>
        <button className="link" onClick={() => setEditing(true)}>
          Change goal
        </button>
      </section>
    );
  }

  return (
    <section className="card goal">
      <h2>{goal ? "Change your goal" : "Set your goal"}</h2>
      <form onSubmit={submit} className="form">
        <label>
          Goal name
          <input name="title" value={values.title} onChange={onChange} placeholder="10K under 50 minutes" />
        </label>
        <div className="row">
          <label>
            Distance (km)
            <input name="distance_km" type="number" min="1" step="0.1" value={values.distance_km} onChange={onChange} required />
          </label>
          <label>
            Target time (min)
            <input name="target_time_min" type="number" min="1" value={values.target_time_min} onChange={onChange} placeholder="optional" />
          </label>
        </div>
        <label>
          Race or goal date
          <input name="target_date" type="date" value={values.target_date} onChange={onChange} required />
        </label>
        <fieldset>
          <legend>Days you can run</legend>
          <div className="days">
            {DAYS.map(([key, label]) => (
              <button
                type="button"
                key={key}
                className={days.includes(key) ? "day on" : "day"}
                aria-pressed={days.includes(key)}
                onClick={() => toggleDay(key)}
              >
                {label}
              </button>
            ))}
          </div>
        </fieldset>
        <label>
          Best time of day
          <select name="preferred_time" value={values.preferred_time} onChange={onChange}>
            <option value="morning">Morning</option>
            <option value="evening">Evening</option>
            <option value="any">Any</option>
          </select>
        </label>
        <button className="primary" type="submit">
          Save goal
        </button>
      </form>
    </section>
  );
}
