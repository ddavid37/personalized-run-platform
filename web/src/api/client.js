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

export const api = {
  getGoal: () => request("GET", "/api/goal"),
  saveGoal: (goal) => request("PUT", "/api/goal", goal),
  getRuns: () => request("GET", "/api/runs"),
  addRun: (run) => request("POST", "/api/runs", run),
  parseRun: (text) => request("POST", "/api/runs/parse", { text }),
  getPlan: () => request("GET", "/api/plan"),
  makePlan: (note) => request("POST", "/api/plan", { note }),
};
