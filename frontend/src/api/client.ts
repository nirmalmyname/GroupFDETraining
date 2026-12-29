import type { Decision, RunView, TradeBreak } from "../types";

// Relative to the app's base URL so it works both locally and behind the Studio proxy.
const API_BASE = `${import.meta.env.BASE_URL}api`;

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!resp.ok) {
    let detail = resp.statusText;
    try {
      const body = await resp.json();
      detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      /* non-JSON error body */
    }
    throw new ApiError(resp.status, detail);
  }
  return (await resp.json()) as T;
}

export const api = {
  listBreaks: () => request<TradeBreak[]>("/breaks"),
  getRun: (breakId: string) => request<RunView>(`/breaks/${encodeURIComponent(breakId)}/run`),
  triage: (breakId: string) =>
    request<RunView>(`/breaks/${encodeURIComponent(breakId)}/triage`, { method: "POST" }),
  decide: (breakId: string, decision: Decision) =>
    request<RunView>(`/breaks/${encodeURIComponent(breakId)}/decision`, {
      method: "POST",
      body: JSON.stringify(decision),
    }),
};
