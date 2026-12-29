// Thin API client (Adapter): the rest of the app never calls fetch directly.
const CODE_KEY = "runcoach.accessCode";

export const accessCode = {
  get: () => localStorage.getItem(CODE_KEY) || "",
  set: (code) => localStorage.setItem(CODE_KEY, code),
};

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(method, path, body) {
  const res = await fetch(path, {
    method,
    headers: { "content-type": "application/json", "x-access-code": accessCode.get() },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new ApiError(data.error || `Request failed (${res.status})`, res.status);
  return data;
}

const realApi = {
  getGoal: () => request("GET", "/api/goal"),
  saveGoal: (goal) => request("PUT", "/api/goal", goal),
  getRuns: () => request("GET", "/api/runs"),
  addRun: (run) => request("POST", "/api/runs", run),
  parseRun: (text) => request("POST", "/api/runs/parse", { text }),
  getPlanned: () => request("GET", "/api/planned"),
  getPlan: () => request("GET", "/api/plan"),
  makePlan: (note) => request("POST", "/api/plan", { note }),
};

// In the demo build (DEMO=1) a fake in-browser API replaces the real one.
// webpack's DefinePlugin makes this condition a constant, so the mock is left
// out of the normal build entirely.
export const api =
  process.env.DEMO === "1"
    ? require("./mockClient").mockApi // eslint-disable-line no-undef
    : realApi;
