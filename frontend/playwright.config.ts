// Part 34.2: the click crawler (frontend/e2e). Start the API, Mailpit and the web app first - see e2e/README.md.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

import { defineConfig, devices } from "@playwright/test";

// The browser: E2E_CHROME if set; else Playwright's own; if that build is not downloaded, the newest Chromium already
// in the Playwright browser folder (saves a download when another tool installed a newer build).
function chrome(): string | undefined {
  if (process.env.E2E_CHROME) return process.env.E2E_CHROME;
  const root = process.env.PLAYWRIGHT_BROWSERS_PATH ?? path.join(os.homedir(), "AppData", "Local", "ms-playwright");
  if (!fs.existsSync(root)) return undefined;
  const builds = fs.readdirSync(root).filter((d) => /^chromium-\d+$/.test(d)).sort((a, b) => Number(b.split("-")[1]) - Number(a.split("-")[1]));
  for (const b of builds) {
    const exe = path.join(root, b, "chrome-win64", "chrome.exe");
    if (fs.existsSync(exe)) return exe;
  }
  return undefined;
}

export default defineConfig({
  testDir: "./e2e",
  testMatch: /.*\.spec\.ts/,
  // one browser at a time: this PC is short on memory, and the crawler walks pages in order
  workers: 1,
  fullyParallel: false,
  timeout: 3 * 60 * 60 * 1000, // Part 34.3: "admin - admin" walks every Settings page (over an hour)
  expect: { timeout: 10_000 },
  reporter: [["list"]],
  outputDir: "e2e/results/playwright",
  use: {
    baseURL: process.env.E2E_WEB ?? "http://127.0.0.1:5174",
    actionTimeout: 5_000,
    navigationTimeout: 30_000,
    trace: "off",
    screenshot: "off",
    ...devices["Desktop Chrome"],
    viewport: { width: 1366, height: 900 },
    launchOptions: { executablePath: chrome() },
  },
});
