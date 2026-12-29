import { useMemo, useState } from "react";
import { useApp } from "../state/AppContext";
import CoachSteps from "./CoachSteps";

const STATUS = {
  ahead: ["Ahead of plan", "good"],
  on_track: ["On track", "good"],
  behind: ["A bit behind", "warn"],
  unrealistic: ["Goal needs a rethink", "bad"],
};

export const WORKOUT = {
  easy: "Easy run",
  tempo: "Tempo",
  intervals: "Intervals",
  long: "Long run",
  rest: "Rest",
  cross: "Bike / gym",
  race: "Race day",
};

const isoDay = (d) => new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);

/** 7 days from today: the coach's plan if there is one, otherwise the runner's own calendar plan. */
function buildWeek(plan, planned) {
  const start = new Date();
  start.setHours(12, 0, 0, 0);
  const byDate = Object.fromEntries((plan?.days || []).map((d) => [d.date, { ...d, from: "coach" }]));
  for (const p of planned || []) {
    if (!byDate[p.date])
      byDate[p.date] = { ...p, why: p.title, target_pace: p.target_pace ? `${p.target_pace}/km` : "", from: p.source || "calendar" };
  }
  return Array.from({ length: 7 }, (_, i) => {
    const d = new Date(start.getTime() + i * 86400000);
    const date = isoDay(d);
    return { date, d, item: byDate[date] || null, today: i === 0 };
  });
}

function WeekStrip({ week, selected, onSelect }) {
  const maxKm = Math.max(8, ...week.map((w) => w.item?.distance_km || 0));
  return (
    <ol className="week" aria-label="Your next 7 days">
      {week.map(({ date, d, item, today }) => {
        const kind = item?.workout || "open";
        const km = item?.distance_km || 0;
        return (
          <li key={date}>
            <button
              className={`day-tile ${kind}${selected === date ? " selected" : ""}${today ? " today" : ""}`}
              onClick={() => onSelect(date)}
              aria-pressed={selected === date}
            >
              <span className="dow">{today ? "Today" : d.toLocaleDateString("en-GB", { weekday: "short" })}</span>
              <span className="dom">{d.getDate()}</span>
              <span className="bar-wrap" aria-hidden="true">
                <span className="bar" style={{ height: `${km ? 18 + (km / maxKm) * 82 : 8}%` }} />
              </span>
              <span className="what">{item ? WORKOUT[item.workout] : "Open"}</span>
              <span className="km">{km ? `${km} km` : "\u00a0"}</span>
            </button>
          </li>
        );
      })}
    </ol>
  );
}

function DayDetail({ entry }) {
  if (!entry) return null;
  const { d, item } = entry;
  const when = d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" });
  if (!item) return <p className="day-detail muted">{when}: nothing planned. Plan your week to fill it in.</p>;
  return (
    <div className="day-detail">
      <p className="dd-head">
        <strong>{WORKOUT[item.workout]}</strong>
        <span className="muted">
          {when}
          {item.time ? `, ${item.time}` : ""}
        </span>
      </p>
      <p>
        {item.why}
        {item.why && !/[.!?]$/.test(item.why) ? "." : ""}
        {item.target_pace ? ` Target pace ${item.target_pace}.` : ""}
      </p>
      <p className="source muted">
        {{ coach: "From your coach", sheet: "From your training sheet", calendar: "From your calendar" }[item.from] || "From your plan"}
      </p>
    </div>
  );
}

export default function PlanPanel() {
  const { state, actions } = useApp();
  const [note, setNote] = useState("");
  const { plan, planStatus, steps, blockedMessage, goal, planned } = state;
  const working = planStatus === "working";
  const week = useMemo(() => buildWeek(planStatus === "blocked" ? null : plan, planned), [plan, planned, planStatus]);
  const [selected, setSelected] = useState(week[0].date);
  const entry = week.find((w) => w.date === selected) || week[0];

  return (
    <section className="panel plan" aria-labelledby="week-heading">
      <div className="plan-head">
        <h2 id="week-heading">Your week</h2>
        {plan && planStatus !== "blocked" && STATUS[plan.on_track] && (
          <span className={`status ${STATUS[plan.on_track][1]}`}>{STATUS[plan.on_track][0]}</span>
        )}
        {plan && planStatus !== "blocked" && <span className="muted total">{plan.total_km} km planned</span>}
      </div>

      <WeekStrip week={week} selected={entry.date} onSelect={setSelected} />
      <DayDetail entry={entry} />

      <div className="coach">
        {plan && planStatus !== "blocked" && <p className="coach-summary">{plan.summary}</p>}
        {planStatus === "blocked" && (
          <div className="blocked" role="status">
            <strong>Blocked by guardrail.</strong> {blockedMessage}
          </div>
        )}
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
            placeholder="Anything about this week? For example: traveling Thursday, legs feel heavy."
            rows={2}
            maxLength={1000}
            aria-label="Note for your coach"
          />
          <button className="primary" disabled={working || !goal}>
            {working ? "Planning…" : plan ? "Re-plan my week" : "Plan my week"}
          </button>
        </form>
        {(working || steps.length > 0) && <CoachSteps steps={steps} working={working} />}
        {plan && planStatus !== "blocked" && plan.adjustments?.length > 0 && (
          <details className="why">
            <summary>Why this week looks like this</summary>
            <ul>
              {plan.adjustments.map((a) => (
                <li key={a}>{a}</li>
              ))}
            </ul>
          </details>
        )}
      </div>
    </section>
  );
}
