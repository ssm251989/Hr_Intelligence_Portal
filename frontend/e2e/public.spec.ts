// Part 34.2a: signed out - login, forgot password, set password, sign-up, careers (list, job, apply, privacy) and the
// candidate / vendor links (with a made-up token: they must say the link is not valid, not crash).
import { test } from "@playwright/test";

import { clickAll, openPage, resetResults, settle } from "./lib/crawl";
import { signIn, watch } from "./lib/session";

const PUBLIC = ["/login", "/forgot-password", "/set-password", "/signup", "/careers", "/careers/privacy"];
const LINKS = ["/status/not-a-real-token", "/bgv-vendor/not-a-real-token", "/verify-letter/not-a-real-token", "/welcome/not-a-real-token",
  "/salary-details/not-a-real-token", "/documents/not-a-real-token", "/joining/not-a-real-token"];

test("signed out - public pages", async ({ page }) => {
  resetResults();
  await signIn(page, "signed_out");
  const w = watch(page);
  const pages = [...PUBLIC];
  // the first open job on the careers page, and its apply page
  await page.goto("/careers");
  await settle(page);
  const job = await page.locator('a[href^="/careers/"]').evaluateAll((as) => as.map((a) => a.getAttribute("href")).find((h) => h && /^\/careers\/[^/]+$/.test(h) && !/privacy/.test(h)));
  if (job) pages.push(job, `${job}/apply`);
  for (const url of pages) {
    await openPage(page, w.take, { area: "signed-out", role: "signed_out", locale: "en", url });
    await clickAll(page, w.take, { area: "signed-out", role: "signed_out", locale: "en", url, max: 40 });
  }
  for (const url of LINKS) await openPage(page, w.take, { area: "signed-out", role: "signed_out", locale: "en", url });
  // a staff page while signed out must go to the login page
  await openPage(page, w.take, { area: "signed-out", role: "signed_out", locale: "en", url: "/jobs" });
});
