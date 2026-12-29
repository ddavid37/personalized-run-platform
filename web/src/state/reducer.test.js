import { initialState, reducer } from "./reducer";

test("planStarted clears old steps and errors", () => {
  const s = reducer({ ...initialState, steps: [{ label: "x" }], error: "boom" }, { type: "planStarted" });
  expect(s.planStatus).toBe("working");
  expect(s.steps).toEqual([]);
  expect(s.error).toBe("");
});

test("planBlocked keeps the guardrail message", () => {
  const s = reducer(initialState, { type: "planBlocked", steps: [], message: "Sorry" });
  expect(s.planStatus).toBe("blocked");
  expect(s.blockedMessage).toBe("Sorry");
});

test("error while planning returns to idle", () => {
  const s = reducer({ ...initialState, planStatus: "working" }, { type: "error", message: "down" });
  expect(s.planStatus).toBe("idle");
});
