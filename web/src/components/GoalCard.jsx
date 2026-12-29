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
  name: "",
  title: "",
  distance_km: "10",
  target_time_min: "",
  target_date: "",
  preferred_time: "morning",
};

function fmtTime(min) {
  if (!min) return null;
  const h = Math.floor(min / 60);
  const m = Math.round(min % 60);
  return h ? `${h}:${String(m).padStart(2, "0")}` : `${m} min`;
}

function fmtDate(iso) {
  return new Date(`${iso}T12:00:00`).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
}

/** The goal, shown as a race bib: the one bold element of the page. */
export function GoalBib({ goal, progress, onEdit }) {
  return (
    <section className="bib" aria-label="Your goal">
      <span className="pin tl" aria-hidden="true" />
      <span className="pin tr" aria-hidden="true" />
      <span className="pin bl" aria-hidden="true" />
      <span className="pin br" aria-hidden="true" />
      <p className="bib-title">{goal.title}</p>
      <p className="bib-number">
        {progress?.days_left}
        <span>days to go</span>
      </p>
      <dl className="bib-facts">
        <div>
          <dt>Distance</dt>
          <dd>{goal.distance_km} km</dd>
        </div>
        {goal.target_time_min && (
          <div>
            <dt>Target</dt>
            <dd>{fmtTime(goal.target_time_min)}</dd>
          </div>
        )}
        {progress?.target_pace && (
          <div>
            <dt>Pace</dt>
            <dd>{progress.target_pace.replace("/km", "")}</dd>
          </div>
        )}
      </dl>
      <p className="bib-date">Race day {fmtDate(goal.target_date)}</p>
      <button className="bib-edit" onClick={onEdit}>
        Change goal
      </button>
    </section>
  );
}

export function GoalForm({ onDone }) {
  const { state, actions } = useApp();
  const { goal } = state;
  const [days, setDays] = useState(goal?.available_days || ["sun", "tue", "thu"]);
  const { values, onChange } = useForm(goal ? { ...EMPTY, ...goal } : EMPTY);

  const toggleDay = (d) => setDays((cur) => (cur.includes(d) ? cur.filter((x) => x !== d) : [...cur, d]));

  const submit = async (e) => {
    e.preventDefault();
    const ok = await actions.saveGoal({ ...values, available_days: days });
    if (ok && onDone) onDone();
  };

  return (
    <section className="panel goal-form">
      <h2>{goal ? "Your profile and goal" : "Set your goal"}</h2>
      <form onSubmit={submit} className="form">
        <label>
          Your name
          <input name="name" value={values.name} onChange={onChange} placeholder="Daniel" />
        </label>
        <label>
          Goal
          <input name="title" value={values.title} onChange={onChange} placeholder="Half marathon under 1:40" />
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
          <legend>Days you can train</legend>
          <div className="days">
            {DAYS.map(([key, label]) => (
              <button type="button" key={key} className={days.includes(key) ? "day on" : "day"} aria-pressed={days.includes(key)} onClick={() => toggleDay(key)}>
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
        <div className="form-actions">
          <button className="primary" type="submit">
            Save goal
          </button>
          {goal && onDone && (
            <button type="button" className="ghost" onClick={onDone}>
              Cancel
            </button>
          )}
        </div>
      </form>
    </section>
  );
}

export default function GoalCard({ editing, setEditing }) {
  const { state } = useApp();
  if (editing || !state.goal) return <GoalForm onDone={state.goal ? () => setEditing(false) : null} />;
  return <GoalBib goal={state.goal} progress={state.progress} onEdit={() => setEditing(true)} />;
}
