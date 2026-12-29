/*
 * Quick add: one bar at the top where the runner types a run in plain words,
 * e.g. "ran 8k in 45 min this morning, felt easy".
 *
 * YOUR TASK (Daniel): build this component so QuickAddBar.test.jsx passes.
 *   cd web && npx jest QuickAddBar
 *
 * Flow:
 *   1. A text input labeled "Add a run" + a submit button. Enter submits too.
 *   2. On submit: const res = await actions.parseRun(text)   (from useApp())
 *      res = { blocked, message, draft: {date, distance_km, duration_min, avg_hr, rpe, notes}, missing: [...] }
 *   3. Show the draft as a preview, e.g. "Tue 29 Dec · 8 km · 45 min · felt 3/10".
 *      If res.missing is not empty, say what's missing in plain words and keep Save disabled.
 *      If res.blocked, show res.message instead.
 *   4. "Save" calls actions.addRun(draft), then clears the bar.
 *      "Edit" (optional) lets the runner fix the text and try again.
 *
 * Use the className "card quick-add" on the outer <section> so it spans the full width.
 */
export default function QuickAddBar() {
  return null;
}
