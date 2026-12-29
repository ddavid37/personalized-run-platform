// All app state changes go through one pure reducer, easy to test.
export const initialState = {
  loading: true,
  goal: null,
  progress: null,
  runs: [],
  weekly: [],
  planned: [], // the runner's own workouts (from their calendar)
  plan: null,
  planStatus: "idle", // idle | working | done | blocked
  steps: [],
  blockedMessage: "",
  error: "",
};

export function reducer(state, action) {
  switch (action.type) {
    case "loaded":
      return { ...state, loading: false, ...action.payload };
    case "goalSaved":
      return { ...state, goal: action.goal, progress: action.progress, error: "" };
    case "runsLoaded":
      return { ...state, runs: action.runs, weekly: action.weekly, error: "" };
    case "planStarted":
      return { ...state, planStatus: "working", steps: [], blockedMessage: "", error: "" };
    case "planDone":
      return { ...state, planStatus: "done", plan: action.plan, steps: action.steps };
    case "planBlocked":
      return { ...state, planStatus: "blocked", steps: action.steps, blockedMessage: action.message };
    case "error":
      return {
        ...state,
        loading: false,
        planStatus: state.planStatus === "working" ? "idle" : state.planStatus,
        error: action.message,
      };
    default:
      return state;
  }
}
