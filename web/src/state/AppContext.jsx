import { createContext, useCallback, useContext, useEffect, useMemo, useReducer } from "react";
import { api } from "../api/client";
import { initialState, reducer } from "./reducer";

const AppContext = createContext(null);

export function AppProvider({ children, client = api }) {
  const [state, dispatch] = useReducer(reducer, initialState);

  const fail = useCallback((e) => dispatch({ type: "error", message: e.message }), []);

  const refreshRuns = useCallback(async () => {
    const { runs, weekly } = await client.getRuns();
    dispatch({ type: "runsLoaded", runs, weekly });
  }, [client]);

  useEffect(() => {
    const planned = client.getPlanned ? client.getPlanned() : Promise.resolve({ planned: [] });
    Promise.all([client.getGoal(), client.getRuns(), client.getPlan(), planned])
      .then(([g, r, p, pl]) =>
        dispatch({
          type: "loaded",
          payload: { goal: g.goal, progress: g.progress, runs: r.runs, weekly: r.weekly, plan: p.plan, planned: pl.planned },
        }),
      )
      .catch(fail);
  }, [client, fail]);

  // Action creators (Facade over the API + reducer).
  const actions = useMemo(
    () => ({
      saveGoal: async (goal) => {
        try {
          const res = await client.saveGoal(goal);
          dispatch({ type: "goalSaved", goal: res.goal, progress: res.progress });
          return true;
        } catch (e) {
          fail(e);
          return false;
        }
      },
      addRun: async (run) => {
        try {
          await client.addRun(run);
          await refreshRuns();
          return true;
        } catch (e) {
          fail(e);
          return false;
        }
      },
      // Plain language -> draft run. Nothing is saved until the runner confirms with addRun.
      parseRun: async (text) => {
        try {
          return await client.parseRun(text);
        } catch (e) {
          fail(e);
          return null;
        }
      },
      makePlan: async (note) => {
        dispatch({ type: "planStarted" });
        try {
          const res = await client.makePlan(note);
          if (res.blocked) dispatch({ type: "planBlocked", steps: res.steps, message: res.message });
          else dispatch({ type: "planDone", plan: res.plan, steps: res.steps });
        } catch (e) {
          fail(e);
        }
      },
    }),
    [client, fail, refreshRuns],
  );

  const value = useMemo(() => ({ state, actions }), [state, actions]);
  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside <AppProvider>");
  return ctx;
}
