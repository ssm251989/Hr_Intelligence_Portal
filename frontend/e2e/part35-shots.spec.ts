// Part 35.5: screenshots for docs/ui/PART35.md - Settings, permission names, history and search in Hindi / Tamil.
//   npx playwright test e2e/part35-shots.spec.ts      (needs the sandbox sign-ins, see e2e/README.md)
import { mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { test, type Page } from "@playwright/test";

import { type Locale, hasToken, saveLanguage, signIn } from "./lib/session";

const OUT = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "docs", "ui", "part35");
mkdirSync(OUT, { recursive: true });

const WORDS = {
  hi: { edit: "अनुमतियाँ बदलें", history: "इतिहास", logo: "लोगो" },
  ta: { edit: "அனுமதிகளை மாற்று", history: "வரலாறு", logo: "லோகோ" },
} as const;

async function settle(page: Page) {
  await page.waitForLoadState("networkidle").catch(() => undefined);
  await page.waitForTimeout(800);
}
const shot = (page: Page, name: string) => page.screenshot({ path: join(OUT, `${name}.png`) });

for (const locale of ["hi", "ta"] as Locale[]) {
  test(`part35 screenshots ${locale}`, async ({ page }) => {
    test.skip(!hasToken("admin"), "no admin sign-in");
    test.setTimeout(180_000);
    await page.setViewportSize({ width: 1366, height: 900 });
    await signIn(page, "admin", locale);
    await saveLanguage(page, "admin", locale);
    const w = WORDS[locale as "hi" | "ta"];
    try {
      await page.goto("/settings/advanced/all");
      await settle(page);
      await shot(page, `${locale}-settings-all`);

      await page.getByRole("button", { name: w.history }).first().click();
      await settle(page);
      await shot(page, `${locale}-setting-history`);
      await page.keyboard.press("Escape");

      await page.goto("/settings/people/roles");
      await settle(page);
      await page.getByRole("button", { name: w.edit }).first().click();
      await settle(page);
      await shot(page, `${locale}-permissions`);
      await page.keyboard.press("Escape");

      await page.goto("/settings");
      await settle(page);
      await page.getByRole("textbox").first().fill(w.logo);
      await settle(page);
      await shot(page, `${locale}-search-logo`);

      for (const [path, name] of [["/settings/data/health", "system-health"], ["/settings/hiring/stages", "stages"], ["/settings/data/audit", "audit"],
        ["/", "home"], ["/autopilot", "autopilot"], ["/candidates/list", "candidates"]] as const) {
        await page.goto(path);
        await settle(page);
        await shot(page, `${locale}-${name}`);
      }
    } finally {
      await saveLanguage(page, "admin", "en");
    }
  });
}
