// Part 34.3: the hiring manager saw "Score against a job description" on the Screening dashboard, but the server
// lets only recruiters and admins use it (ui_jd_screening_router.py): the list answered 403 and so would "Score".
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

const auth = vi.hoisted(() => ({ role: "hiring_manager" }));
vi.mock("../auth/AuthContext", () => ({ useAuth: () => ({ can: (allowed: string[]) => allowed.includes(auth.role) }) }));
vi.mock("../components/modules/ByModule", () => ({ useModuleActive: () => true }));
vi.mock("../components/ScreeningDashboardStats", () => ({ default: () => <div>stats</div> }));
vi.mock("../components/scoring/ScoringRulesLink", () => ({ default: () => null }));
vi.mock("../components/screening/JdScreeningPanel", () => ({ default: () => <div>jd panel</div> }));
vi.mock("../ui-kit", () => ({ PageHeader: () => null }));

import ScreeningDashboardPage from "./ScreeningDashboardPage";

describe("ScreeningDashboardPage", () => {
  it.each([
    ["hiring_manager", false],
    ["recruiter", true],
    ["admin", true],
  ])("job-description scoring for %s: %s", (role, shown) => {
    auth.role = role;
    render(<MemoryRouter><ScreeningDashboardPage /></MemoryRouter>);
    expect(screen.getByText("stats")).toBeInTheDocument();
    expect(Boolean(screen.queryByText("jd panel"))).toBe(shown);
  });
});
