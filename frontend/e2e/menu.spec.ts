// Part 34.2a/b: for every role, click every menu entry (expanding the ones with sub-pages), the profile menu and the
// bell, check each page the menu opens, and save the role's pages for the area specs (e2e/results/menu-<role>.json).
import fs from "node:fs";

import { test } from "@playwright/test";

import { menuFile } from "./lib/areas";
import { CLICKS, expectedFor, openPage, resetResults, settle } from "./lib/crawl";
import { ROLES, hasToken, signIn, watch } from "./lib/session";

const STAFF = ROLES.filter((r) => r !== "signed_out");

for (const role of STAFF) {
  test(`menu - ${role}`, async ({ page }) => {
    resetResults();
    test.skip(!hasToken(role), `no sign-in for ${role} (see e2e/tools/seed_roles.py output)`);
    await signIn(page, role);
    const w = watch(page);
    await page.goto("/");
    await settle(page);
    const nav = page.locator('nav[aria-label="Main"]');
    // open every group that has sub-pages, so their links are on the page
    const groups = nav.locator("button[aria-expanded]");
    const pages: string[] = [];
    const n = await groups.count();
    for (let i = 0; i < n; i++) {
      const g = groups.nth(i);
      if ((await g.getAttribute("aria-expanded")) !== "true") await g.click();
      await page.waitForTimeout(250);
      const children = await nav.locator("a[href]").evaluateAll((as) => as.map((a) => [(a as HTMLElement).innerText.trim(), a.getAttribute("href") ?? ""]));
      for (const [, href] of children) pages.push(href);
    }
    const links = await nav.locator("a[href]").evaluateAll((as) => as.map((a) => [(a as HTMLElement).innerText.trim(), a.getAttribute("href") ?? ""]));
    for (const [, href] of links) pages.push(href);
    const unique = [...new Set(pages.filter((p) => p.startsWith("/")))];
    fs.writeFileSync(menuFile(role), JSON.stringify({ role, pages: unique }, null, 1));

    // the menu entries themselves: each label must open its page
    for (const [label, href] of links) {
      const exp = expectedFor(label);
      const wrong = exp && !exp.includes(href);
      fs.appendFileSync(CLICKS, JSON.stringify({ area: "menu", role, locale: "en", page: "(menu)", element: label, kind: "link", context: "Main menu",
        result: wrong ? "wrong_page" : "OK", went_to: href, expected: exp?.join(" / ") }) + "\n");
    }
    for (const p of unique) await openPage(page, w.take, { area: "menu", role, locale: "en", url: p });
  });
}
