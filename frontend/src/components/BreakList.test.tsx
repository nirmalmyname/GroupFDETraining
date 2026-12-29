import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { breakFixture } from "../test/fixtures";
import { BreakList } from "./BreakList";

describe("BreakList", () => {
  it("shows an empty state", () => {
    render(<BreakList breaks={[]} selectedId={null} onSelect={vi.fn()} />);
    expect(screen.getByText("No open breaks.")).toBeInTheDocument();
  });

  it("lists breaks with status and selects on click", async () => {
    const onSelect = vi.fn();
    render(<BreakList breaks={[breakFixture]} selectedId={null} onSelect={onSelect} />);
    expect(screen.getByText("CP-ALPHA")).toBeInTheDocument();
    expect(screen.getByText("Open")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "BRK-0001" }));
    expect(onSelect).toHaveBeenCalledWith("BRK-0001");
  });
});
