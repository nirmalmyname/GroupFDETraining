import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { ApprovalPanel } from "./ApprovalPanel";

const DRAFT = "Dear colleague, please amend your SSI.";

function setup() {
  const onDecide = vi.fn();
  render(<ApprovalPanel draftMessage={DRAFT} onDecide={onDecide} />);
  return { onDecide, user: userEvent.setup() };
}

describe("ApprovalPanel", () => {
  it("cannot approve or reject without a named reviewer (four-eyes)", () => {
    setup();
    expect(screen.getByRole("button", { name: "Approve" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Reject" })).toBeDisabled();
  });

  it("approves the unedited draft", async () => {
    const { onDecide, user } = setup();
    await user.type(screen.getByLabelText("Reviewer"), "analyst1");
    await user.click(screen.getByRole("button", { name: "Approve" }));
    expect(onDecide).toHaveBeenCalledWith(
      expect.objectContaining({ action: "approve", reviewer: "analyst1", edited_message: undefined }),
    );
  });

  it("sends an edit decision when the draft was changed", async () => {
    const { onDecide, user } = setup();
    const box = screen.getByLabelText("Draft message to counterparty");
    await user.clear(box);
    await user.type(box, "New wording");
    await user.type(screen.getByLabelText("Reviewer"), "analyst1");
    await user.click(screen.getByRole("button", { name: "Approve with edits" }));
    expect(onDecide).toHaveBeenCalledWith(
      expect.objectContaining({ action: "edit", edited_message: "New wording" }),
    );
  });

  it("rejects with a comment", async () => {
    const { onDecide, user } = setup();
    await user.type(screen.getByLabelText("Reviewer"), "analyst1");
    await user.type(screen.getByLabelText("Comment (optional)"), "wrong SOP");
    await user.click(screen.getByRole("button", { name: "Reject" }));
    expect(onDecide).toHaveBeenCalledWith(
      expect.objectContaining({ action: "reject", comment: "wrong SOP" }),
    );
  });
});
