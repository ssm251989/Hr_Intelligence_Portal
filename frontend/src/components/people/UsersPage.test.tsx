import { render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import UsersPage from "./UsersPage";

// Part 34.3: the click crawl changed the signed-in admin's own role on this screen and locked them out at once.
// Your own row's role can't be changed (the server refuses it too); everyone else's can.
const ROWS = vi.hoisted(() => [
  { id: "u1", email: "me@example.com", full_name: "Me Admin", role: "admin", roles: [], active: true, two_step: false, locked: false, is_me: true },
  { id: "u2", email: "rec@example.com", full_name: "Ravi Recruiter", role: "recruiter", roles: [], active: true, two_step: false, locked: false, is_me: false },
]);

vi.mock("../../api/client", async (importOriginal) => ({
  ...(await importOriginal<typeof import("../../api/client")>()),
  http: { get: vi.fn().mockResolvedValue(ROWS), post: vi.fn(), patch: vi.fn() },
}));

describe("UsersPage", () => {
  it("does not let you change your own role", async () => {
    render(<UsersPage />);
    const mine = (await screen.findByText(/Me Admin/)).closest("tr")!;
    const theirs = screen.getByText(/Ravi Recruiter/).closest("tr")!;
    expect(within(mine).getByRole("combobox")).toHaveAttribute("aria-disabled", "true");
    expect(within(theirs).getByRole("combobox")).not.toHaveAttribute("aria-disabled");
  });
});
