// Part 34.2d: walk every menu page again in Hindi and Tamil and list English words left on each page.
import { test } from "@playwright/test";

import { AREAS, pagesFor } from "./lib/areas";
import { MAP, openPage, resetResults } from "./lib/crawl";
import { type Locale, ROLES, hasToken, saveLanguage, signIn, watch } from "./lib/session";

const LOCALES: Locale[] = ["hi", "ta"];
const STAFF = ROLES.filter((r) => r !== "signed_out");

for (const locale of LOCALES) {
  for (const role of STAFF) {
    test(`language ${locale} - ${role}`, async ({ page }) => {
      resetResults();
      test.skip(!hasToken(role), `no sign-in for ${role} (see e2e/tools/seed_roles.py output)`);
      await signIn(page, role, locale);
      // the signed-in language is the person's saved setting, not the browser's (runs before Part 34.3's fix were in English)
      await saveLanguage(page, role, locale);
      try {
        const w = watch(page);
        let pages = AREAS.flatMap((a) => pagesFor(role, a));
        if (role === "admin") pages = [...new Set([...pages, ...MAP.settings.map((s) => s.path)])];
        for (const url of pages) await openPage(page, w.take, { area: `language-${locale}`, role, locale, url, english: true });
      } finally {
        await saveLanguage(page, role, "en");
      }
    });
  }
  test(`language ${locale} - signed out`, async ({ page }) => {
    await signIn(page, "signed_out", locale);
    const w = watch(page);
    for (const url of ["/login", "/forgot-password", "/careers"]) await openPage(page, w.take, { area: `language-${locale}`, role: "signed_out", locale, url, english: true });
  });
}
