// Part 34.2b: one test per (menu area x role) - open each page of the area the role has, check it, click everything on
// it. Run one area:  npx playwright test e2e/areas.spec.ts -g "hiring"   (see e2e/README.md)
// Settings: the admin walks every page of the Settings catalog (settings/catalog.tsx), the others only /settings.
import { test } from "@playwright/test";

import { AREAS, pagesFor } from "./lib/areas";
import { MAP, clickAll, openPage, resetResults } from "./lib/crawl";
import { ROLES, hasToken, signIn, watch } from "./lib/session";

const STAFF = ROLES.filter((r) => r !== "signed_out");
const ONLY = process.env.E2E_PAGES?.split(",").filter(Boolean); // e.g. E2E_PAGES=/jobs,/settings/company/branding

for (const area of AREAS) {
  for (const role of STAFF) {
    test(`${area} - ${role}`, async ({ page }) => {
      resetResults();
      test.skip(!hasToken(role), `no sign-in for ${role} (see e2e/tools/seed_roles.py output)`);
      await signIn(page, role);
      const w = watch(page);
      let pages = pagesFor(role, area);
      if (area === "admin" && role === "admin") pages = [...new Set([...pages, ...MAP.settings.map((s) => s.path)])];
      if (ONLY) pages = pages.filter((p) => ONLY.includes(p));
      for (const url of pages) {
        const row = await openPage(page, w.take, { area, role, locale: "en", url });
        if (row.result === "error" && /blank screen|navigation failed/.test(row.detail.join(" "))) continue;
        await clickAll(page, w.take, { area, role, locale: "en", url });
      }
    });
  }
}
