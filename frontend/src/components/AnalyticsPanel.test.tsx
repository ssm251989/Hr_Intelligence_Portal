import { render } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import AnalyticsPanel from "./AnalyticsPanel";

// Part 34.3: /reports (the Reports module) always showed this panel, whose data comes from the separate Analytics
// module - with Analytics off every visit made two calls that came back 404 "module isn't enabled".
const m = vi.hoisted(() => ({ datasets: vi.fn(), reports: vi.fn(), modules: ["reports"] as string[] | undefined }));

vi.mock("../api/client", async (importOriginal) => ({
  ...(await importOriginal<typeof import("../api/client")>()),
  intelligenceApi: { datasets: m.datasets, reports: m.reports, runReport: vi.fn(), saveReport: vi.fn() },
}));
vi.mock("../bootstrap/MeBootstrapContext", () => ({
  useMeBootstrap: () => ({ data: { modules: m.modules }, loading: false, can: () => true, aiFeature: () => false, reload: () => undefined }),
}));

describe("AnalyticsPanel", () => {
  beforeEach(() => {
    m.datasets.mockReset().mockResolvedValue([]);
    m.reports.mockReset().mockResolvedValue([]);
  });

  it("asks for nothing and shows nothing when the Analytics module is off", () => {
    m.modules = ["reports"];
    const { container } = render(<AnalyticsPanel />);
    expect(m.datasets).not.toHaveBeenCalled();
    expect(container).toBeEmptyDOMElement();
  });

  it("loads its datasets when the Analytics module is on", () => {
    m.modules = ["reports", "analytics"];
    render(<AnalyticsPanel />);
    expect(m.datasets).toHaveBeenCalled();
  });
});
