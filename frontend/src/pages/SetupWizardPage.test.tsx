import { render, screen, waitFor } from "@testing-library/react";
import { ThemeProvider } from "@mui/material/styles";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import { createAppTheme } from "../theme/createAppTheme";
import SetupWizardPage from "./SetupWizardPage";

// Part 34.3: someone without access to company setup saw "You don't have access to this" AND a loading spinner
// that never stopped under it (the crawl waited 15 s on it). Once loading has failed, the spinner goes.
vi.mock("../api/client", async (importOriginal) => {
  const real = await importOriginal<typeof import("../api/client")>();
  return { ...real, experienceApi: { ...real.experienceApi, setupProgress: () => Promise.reject(new real.ApiError(403, "Missing permission")) } };
});
vi.mock("../api/setupApi", async (importOriginal) => {
  const real = await importOriginal<typeof import("../api/setupApi")>();
  const { ApiError: Err } = await import("../api/client");
  return { ...real, setupApi: { ...real.setupApi, values: () => Promise.reject(new Err(403, "Missing permission")) } };
});
vi.mock("../bootstrap/BootstrapContext", () => ({ useBootstrap: () => ({ reload: () => undefined }) }));
vi.mock("../bootstrap/MeBootstrapContext", () => ({ useMeBootstrap: () => ({ reload: () => undefined, data: null, can: () => false }) }));

describe("SetupWizardPage", () => {
  it("stops the spinner when it can't load", async () => {
    render(<ThemeProvider theme={createAppTheme("light")}><MemoryRouter><SetupWizardPage /></MemoryRouter></ThemeProvider>);
    await waitFor(() => expect(screen.queryByRole("progressbar")).not.toBeInTheDocument());
    expect(await screen.findByText(/don't have access/i)).toBeInTheDocument();
  });
});
