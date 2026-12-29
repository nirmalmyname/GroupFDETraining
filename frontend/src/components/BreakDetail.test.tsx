import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { api } from "../api/client";
import { awaitingRun, breakFixture } from "../test/fixtures";
import type { RunView } from "../types";
import { BreakDetail } from "./BreakDetail";

const emptyRun: RunView = { ...awaitingRun, thread_id: "", status: "open", triage: null, proposal: null };

describe("BreakDetail", () => {
  it("runs triage and shows the proposal with citations and the approval gate", async () => {
    vi.spyOn(api, "getRun").mockResolvedValue(emptyRun);
    const triage = vi.spyOn(api, "triage").mockResolvedValue(awaitingRun);
    const onChanged = vi.fn();

    render(<BreakDetail brk={breakFixture} onChanged={onChanged} />);
    await userEvent.click(screen.getByRole("button", { name: "Run copilot triage" }));

    expect(triage).toHaveBeenCalledWith("BRK-0001");
    expect(await screen.findByText("ssi_mismatch")).toBeInTheDocument();
    expect(screen.getByText("SOP-001")).toBeInTheDocument();
    expect(screen.getByRole("region", { name: "Approval" })).toBeInTheDocument();
    expect(onChanged).toHaveBeenCalled();
  });

  it("submits the analyst decision and shows the outcome", async () => {
    vi.spyOn(api, "getRun").mockResolvedValue(awaitingRun);
    const decide = vi.spyOn(api, "decide").mockResolvedValue({
      ...awaitingRun,
      status: "resolved",
      outcome: "Message queued to CP-ALPHA (simulated)",
    });

    render(<BreakDetail brk={breakFixture} onChanged={vi.fn()} />);
    await userEvent.type(await screen.findByLabelText("Reviewer"), "analyst1");
    await userEvent.click(screen.getByRole("button", { name: "Approve" }));

    expect(decide).toHaveBeenCalledWith("BRK-0001", expect.objectContaining({ action: "approve" }));
    expect(await screen.findByText(/Message queued to CP-ALPHA/)).toBeInTheDocument();
    expect(screen.queryByRole("region", { name: "Approval" })).not.toBeInTheDocument();
  });

  it("shows API errors", async () => {
    vi.spyOn(api, "getRun").mockResolvedValue(emptyRun);
    vi.spyOn(api, "triage").mockRejectedValue(new Error("Break BRK-0001 not found"));

    render(<BreakDetail brk={breakFixture} onChanged={vi.fn()} />);
    await userEvent.click(screen.getByRole("button", { name: "Run copilot triage" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("not found");
  });
});
