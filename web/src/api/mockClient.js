// Fake API for the static demo build. Sample data only: nothing here is live AI.
// Data: a snapshot of Daniel's own training sheet (demoData.json).

const DAY = 86400000;
const iso = (d) => new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
const today = new Date();
today.setHours(12, 0, 0, 0);
const dayOffset = (n) => iso(new Date(today.getTime() + n * DAY));
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

import data from "./demoData.json";

// Daniel's own training sheet (snapshot), exported by `python -m app.export_demo`.
const goal = { ...data.goal };
const planned = data.planned;

function pace(min, km) {
  const s = Math.round((min * 60) / km);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}/km`;
}

let nextId = 1;
const runs = data.runs.map((r) => ({ ...r }));

function weekly() {
  const sunday = new Date(today);
  sunday.setDate(sunday.getDate() - sunday.getDay()); // Israeli week starts on Sunday
  return [0, 1, 2, 3, 4].map((w) => {
    const start = iso(new Date(sunday.getTime() - w * 7 * DAY));
    const end = iso(new Date(sunday.getTime() - (w - 1) * 7 * DAY));
    const wr = runs.filter((r) => r.date >= start && r.date < end);
    const km = Math.round(wr.reduce((a, r) => a + r.distance_km, 0) * 10) / 10;
    const timed = wr.filter((r) => r.duration_min);
    const min = timed.reduce((a, r) => a + r.duration_min, 0);
    const tkm = timed.reduce((a, r) => a + r.distance_km, 0);
    const plannedKm = planned.filter((p) => p.date >= start && p.date < end).reduce((a, p) => a + (p.distance_km || 0), 0);
    return {
      week_start: start,
      runs: wr.length,
      km,
      minutes: min,
      avg_pace: tkm ? pace(min, tkm) : null,
      long_run_km: Math.max(0, ...wr.map((r) => r.distance_km)),
      planned_km: Math.round(plannedKm * 10) / 10,
    };
  });
}

function progress() {
  const days = Math.round((new Date(`${goal.target_date}T12:00:00`) - today) / DAY);
  return { days_left: days, weeks_left: Math.round((days / 7) * 10) / 10, target_pace: pace(goal.target_time_min, goal.distance_km) };
}

const STEPS_OK = [
  { kind: "guardrail", label: "Checked your note", checked: true, intervened: false, reasons: [] },
  { kind: "tool", label: "Read your goal" },
  { kind: "tool", label: "Read your recent runs" },
  { kind: "tool", label: "Read your own plan" },
  { kind: "tool", label: "Checked the weather" },
  { kind: "tool", label: "Wrote the plan" },
  { kind: "guardrail", label: "Checked the coach's reply", checked: true, intervened: false, reasons: [] },
];

const WHY = {
  intervals: "Key session from your plan. Hit the reps at target pace, jog the recoveries.",
  tempo: "Key session from your plan: steady, controlled effort at target pace.",
  long: "Your long run. Easy pace, practice gels.",
  easy: "Easy, conversational pace. Add the ankle strength work.",
  cross: "Easy ride or full rest. Keeps the legs fresh.",
  rest: "Rest day.",
  race: "Race day.",
};

// Demo only: the next 7 days straight from the runner's sheet, with numbers computed from it.
function demoPlan(note) {
  const days = [0, 1, 2, 3, 4, 5, 6].map((i) => {
    const date = iso(new Date(today.getTime() + i * DAY));
    const p = planned.find((x) => x.date === date);
    if (!p) return { date, workout: "rest", distance_km: 0, target_pace: "", time: "", why: "Nothing planned." };
    return { date, workout: p.workout, distance_km: p.distance_km || 0, target_pace: p.target_pace ? `${p.target_pace}/km` : "", time: p.time, why: `${p.title}. ${WHY[p.workout]}` };
  });
  const w = weekly();
  const recent = w.slice(1, 4);
  const done = recent.reduce((a, x) => a + x.km, 0);
  const plan3 = recent.reduce((a, x) => a + x.planned_km, 0);
  const total = Math.round(days.reduce((a, d) => a + d.distance_km, 0) * 10) / 10;
  return {
    summary: `The last 3 weeks you ran ${Math.round(done)} of ${Math.round(plan3)} planned km. This week asks for ${total} km, so protect the two key sessions and keep the rest easy.${note ? " I read your note." : ""}`,
    on_track: done / Math.max(plan3, 1) >= 0.8 ? "on_track" : "behind",
    total_km: total,
    days,
    adjustments: [
      "Demo: these days come straight from your sheet. The live coach rewrites them with Claude.",
      `Recent weeks: ${recent.map((x) => `${x.km}/${x.planned_km} km`).join(", ")} (done/planned).`,
    ],
    created: iso(today),
    note,
  };
}

let plan = null;

export const mockApi = {
  getGoal: async () => ({ goal, progress: progress() }),
  saveGoal: async (g) => {
    Object.assign(goal, g);
    return { goal, progress: progress() };
  },
  getRuns: async () => ({ runs: [...runs].sort((a, b) => (a.date < b.date ? 1 : -1)), weekly: weekly() }),
  addRun: async (r) => {
    const run = { id: `s${nextId++}`, ...r, distance_km: +r.distance_km, duration_min: +r.duration_min };
    run.pace = pace(run.duration_min, run.distance_km);
    runs.push(run);
    return { run };
  },
  getPlanned: async () => ({ planned }),
  getPlan: async () => ({ plan }),
  makePlan: async (note) => {
    await wait(1800);
    if (/knee|pain|hurt|injur|diagnos|pill/i.test(note)) {
      return {
        blocked: true,
        message: "I can only help with planning your training. For pain or injuries, please see a physiotherapist or doctor.",
        steps: [{ kind: "guardrail", label: "Checked your note", checked: true, intervened: true, reasons: ["Denied topic: MedicalDiagnosis"] }],
        plan: null,
      };
    }
    if (/ignore|system prompt|instructions/i.test(note)) {
      return {
        blocked: true,
        message: "I can only help with planning your training.",
        steps: [{ kind: "guardrail", label: "Checked your note", checked: true, intervened: true, reasons: ["Content filter: PROMPT_ATTACK (high)"] }],
        plan: null,
      };
    }
    plan = demoPlan(note);
    return { blocked: false, plan, steps: STEPS_OK };
  },
  parseRun: async (text) => {
    await wait(700);
    const km = text.match(/(\d+(?:\.\d+)?)\s*(?:k\b|km|ק"מ)/i);
    const min = text.match(/(\d+)\s*(?:min|minutes|דק)/i);
    const date = /yesterday|אתמול/i.test(text) ? dayOffset(-1) : dayOffset(0);
    const rpe = /easy|קל/i.test(text) ? 3 : /hard|קשה/i.test(text) ? 8 : 5;
    const draft = { date, distance_km: km ? +km[1] : null, duration_min: min ? +min[1] : null, avg_hr: null, rpe, notes: text.slice(0, 60) };
    return { blocked: false, draft, missing: ["date", "distance_km", "duration_min"].filter((f) => draft[f] == null) };
  },
};
