import { describe, expect, it, vi } from "vitest";
import { api, ApiError } from "./client";

function mockFetch(status: number, body: unknown) {
  return vi.spyOn(globalThis, "fetch").mockResolvedValue(
    new Response(JSON.stringify(body), {
      status,
      headers: { "Content-Type": "application/json" },
    }),
  );
}

describe("api client", () => {
  it("calls the backend under the /api prefix", async () => {
    const fetchSpy = mockFetch(200, []);
    await api.listBreaks();
    expect(fetchSpy).toHaveBeenCalledWith("/api/breaks", expect.anything());
  });

  it("posts the decision as JSON", async () => {
    const fetchSpy = mockFetch(200, {});
    await api.decide("BRK-0001", { action: "approve", reviewer: "a" });
    const [url, init] = fetchSpy.mock.calls[0];
    expect(url).toBe("/api/breaks/BRK-0001/decision");
    expect(init?.method).toBe("POST");
    expect(JSON.parse(init?.body as string)).toEqual({ action: "approve", reviewer: "a" });
  });

  it("raises ApiError with the FastAPI detail message", async () => {
    mockFetch(409, { detail: "BRK-0001 is already awaiting approval" });
    const err = await api.triage("BRK-0001").catch((e) => e);
    expect(err).toBeInstanceOf(ApiError);
    expect(err.status).toBe(409);
    expect(err.message).toBe("BRK-0001 is already awaiting approval");
  });
});
