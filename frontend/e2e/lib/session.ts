// Part 34.2: sign a role in (token from e2e/tools/seed_roles.py), pick the language, and watch every page for
// errors: page errors, console errors, failed API calls (4xx/5xx).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import type { Page } from "@playwright/test";

const HERE = path.dirname(fileURLToPath(import.meta.url)); // ES module: no __dirname

export type Role = "admin" | "recruiter" | "hiring_manager" | "interviewer" | "employee" | "signed_out";
export const ROLES: Role[] = ["admin", "recruiter", "hiring_manager", "interviewer", "employee", "signed_out"];
export type Locale = "en" | "hi" | "ta";

const AUTH = path.resolve(HERE, "..", ".auth", "tokens.json");
const MAP = path.resolve(HERE, "..", "route-map.json");
/** every page / module tour id (from the route map), so no tour covers the page the crawler is clicking */
const TOURS: string[] = fs.existsSync(MAP) ? JSON.parse(fs.readFileSync(MAP, "utf-8")).tours ?? [] : [];

/** false when e2e/tools/seed_roles.py could not make a sign-in for the role (e.g. no employee in the sandbox) */
export function hasToken(role: Role): boolean {
  if (role === "signed_out") return true;
  if (!fs.existsSync(AUTH)) return false;
  return Boolean(JSON.parse(fs.readFileSync(AUTH, "utf-8")).tokens?.[role]);
}

export function tokenFor(role: Role): string | null {
  if (role === "signed_out") return null;
  if (!fs.existsSync(AUTH)) throw new Error("No e2e/.auth/tokens.json - run e2e/tools/seed_roles.py first (see e2e/README.md)");
  const t = JSON.parse(fs.readFileSync(AUTH, "utf-8")).tokens?.[role];
  if (!t) throw new Error(`No token for ${role} in e2e/.auth/tokens.json`);
  return t;
}

export async function signIn(page: Page, role: Role, locale: Locale = "en") {
  const token = tokenFor(role);
  await page.addInitScript(
    ([tok, loc, tours]) => {
      try {
        if (tok) window.localStorage.setItem("hr_automation_token", tok);
        else window.localStorage.removeItem("hr_automation_token");
        window.localStorage.setItem("hrms.locale", loc);
        // the welcome tours would cover the page on first visit
        window.localStorage.setItem("hrms.tours.seen", JSON.stringify(tours));
        window.localStorage.setItem("hrms.pagetours.seen", JSON.stringify(tours));
      } catch {
        /* private mode */
      }
    },
    [token, locale, TOURS] as const,
  );
}

export interface Problem {
  kind: "page_error" | "console_error" | "api_error";
  text: string;
}

/** Collects problems; `take()` returns and clears what happened since the last call. */
export function watch(page: Page) {
  let bucket: Problem[] = [];
  page.on("pageerror", (e) => bucket.push({ kind: "page_error", text: String(e.message).slice(0, 300) }));
  page.on("console", (m) => {
    if (m.type() !== "error") return;
    const text = m.text();
    // a failed request is reported below with its URL; React dev warnings are not errors of the page
    if (/Failed to load resource|Download the React DevTools|^Warning: /.test(text)) return;
    bucket.push({ kind: "console_error", text: text.slice(0, 300) });
  });
  page.on("response", (r) => {
    const u = r.url();
    if (r.status() >= 400 && /\/api\//.test(u)) {
      bucket.push({ kind: "api_error", text: `${r.status()} ${r.request().method()} ${u.replace(/^https?:\/\/[^/]+/, "")}`.slice(0, 300) });
    }
  });
  return {
    take(): Problem[] {
      const out = bucket;
      bucket = [];
      return out;
    },
  };
}

/** A signed-in person's language is their own saved setting on the server (bootstrap `locale`, Part 15 C) - the browser's
 *  "hrms.locale" only counts before sign-in. Save it the way the profile menu does (PUT /api/v1/me/preferences), from
 *  inside the app so the call goes to the same API with the same sign-in. Call again with "en" when done. */
export async function saveLanguage(page: Page, role: Role, locale: Locale) {
  const token = tokenFor(role);
  if (!token) return;
  const api: string = JSON.parse(fs.readFileSync(AUTH, "utf-8")).api;
  if (!page.url().startsWith("http")) await page.goto("/login"); // a fresh tab (about:blank) can't call the API
  const status = await page.evaluate(
    async ([base, tok, loc]) =>
      (await fetch(`${base}/api/v1/me/preferences`, { method: "PUT", headers: { Authorization: `Bearer ${tok}`, "Content-Type": "application/json" }, body: JSON.stringify({ locale: loc }) })).status,
    [api, token, locale] as const,
  );
  if (status >= 400) throw new Error(`could not save language ${locale} for ${role}: ${status}`);
}
