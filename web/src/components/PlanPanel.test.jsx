import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { AppProvider } from "../state/AppContext";
import PlanPanel from "./PlanPanel";

const goal = { title: "10K", distance_km: 10, target_date: "2027-03-05", available_days: ["sun"], preferred_time: "morning" };

function fakeClient(planResponse) {
  return {
    getGoal: async () => ({ goal, progress: { days_left: 74 } }),
    getRuns: async () => ({ runs: [], weekly: [] }),
    getPlan: async () => ({ plan: null }),
    makePlan: jest.fn(async () => planResponse),
  };
}

test("shows the guardrail block message", async () => {
  const client = fakeClient({ blocked: true, message: "Sorry, I can't help with that.", steps: [{ kind: "guardrail", label: "Checked your note", intervened: true, checked: true, reasons: ["Denied topic: MedicalDiagnosis"] }] });
  render(
    <AppProvider client={client}>
      <PlanPanel />
    </AppProvider>,
  );
  fireEvent.change(screen.getByRole("textbox"), { target: { value: "diagnose my knee" } });
  const button = await screen.findByRole("button", { name: /plan my week/i });
  await waitFor(() => expect(button).toBeEnabled());
  fireEvent.click(button);
  expect(await screen.findByText(/Blocked by guardrail/)).toBeInTheDocument();
  expect(client.makePlan).toHaveBeenCalledWith("diagnose my knee");
});

test("renders the plan days", async () => {
  const plan = { summary: "Nice week.", on_track: "on_track", total_km: 6, adjustments: [], days: [{ date: new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10), workout: "easy", distance_km: 6, target_pace: "5:45/km", time: "07:00", why: "cool morning" }] };
  render(
    <AppProvider client={fakeClient({ blocked: false, plan, steps: [] })}>
      <PlanPanel />
    </AppProvider>,
  );
  const button = await screen.findByRole("button", { name: /plan my week/i });
  await waitFor(() => expect(button).toBeEnabled());
  fireEvent.click(button);
  expect(await screen.findByText("Nice week.")).toBeInTheDocument();
  expect(screen.getAllByText("Easy run").length).toBeGreaterThan(0); // in the week strip and the day detail
  expect(screen.getByText("On track")).toBeInTheDocument();
});
