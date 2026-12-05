// Part 34.2e: phone width (390 px) - every page loads, nothing scrolls sideways, and the menu opens.
import { expect, test } from "@playwright/test";

import { AREAS, pagesFor } from "./lib/areas";
import { CLICKS, openPage, resetResults, settle } from "./lib/crawl";
import { ROLES, hasToken, signIn, watch } from "./lib/session";
import fs from "node:fs";

test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });

for (const role of ROLES) {
  test(`phone - ${role}`, async ({ page }) => {
    resetResults();
    test.skip(!hasToken(role), `no sign-in for ${role} (see e2e/tools/seed_roles.py output)`);
    await signIn(page, role);
    const w = watch(page);
    const pages = role === "signed_out" ? ["/login", "/forgot-password", "/careers", "/careers/privacy"] : AREAS.flatMap((a) => pagesFor(role, a));
    for (const url of pages) await openPage(page, w.take, { area: "phone", role, locale: "en", url, phone: true });
    if (role === "signed_out") return;
    // the menu button opens the menu
    await page.goto("/");
    await settle(page);
    const btn = page.getByRole("button", { name: "Open menu" });
    let result = "OK", detail = "";
    if (!(await btn.count())) { result = "error"; detail = "no menu button at 390 px"; }
    else {
      await btn.first().click();
      const nav = page.locator('nav[aria-label="Main"]').filter({ visible: true });
      await expect(nav.first()).toBeVisible({ timeout: 5_000 }).catch(() => { result = "error"; detail = "menu did not open"; });
    }
    fs.appendFileSync(CLICKS, JSON.stringify({ area: "phone", role, locale: "en", page: "/", element: "Open menu", kind: "button", context: "", result, went_to: "/", detail }) + "\n");
  });
}
