// Part 34.2b: open a page, check it, then click every button / link / tab / menu item / dropdown on it once and
// record where each click went. One JSON line per element in e2e/results/clicks.jsonl (report: e2e/tools/report.mjs).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import type { Locator, Page } from "@playwright/test";

import type { Locale, Problem, Role } from "./session";

const HERE = path.dirname(fileURLToPath(import.meta.url)); // ES module: no __dirname

const RESULTS = path.resolve(HERE, "..", "results");
const SHOTS = path.join(RESULTS, "shots");
export const CLICKS = path.join(RESULTS, "clicks.jsonl");
export const PAGES = path.join(RESULTS, "pages.jsonl");

interface MapFile {
  menu: { label: string; path: string }[];
  settings: { label: string; heading: string; path: string; keywords: string; category: string }[];
  links: { label: string; target: string; route: string | null }[];
  routes: { path: string }[];
  i18nKeys: string[];
}
export const MAP: MapFile = JSON.parse(fs.readFileSync(path.resolve(HERE, "..", "route-map.json"), "utf-8"));
const KEYS = new Set(MAP.i18nKeys);

export type Result = "OK" | "wrong_page" | "error" | "dead" | "skipped" | "check";
export interface ClickRow {
  area: string; role: Role; locale: Locale; page: string; element: string; kind: string; context: string;
  result: Result; went_to: string; expected?: string; detail?: string; problems?: Problem[]; screenshot?: string;
}
export interface PageRow {
  area: string; role: Role; locale: Locale; url: string; landed: string; result: Result; heading: string; detail: string[];
  problems: Problem[]; english?: string[]; overflow?: number; screenshot?: string;
}

/** What the page shows: its HTML plus every field's value (React keeps typed values out of the HTML). The whole text,
 *  not its length - "Move down" swaps two questions and the length stays the same. */
async function snapshot(page: Page, scope: string): Promise<string> {
  return page.locator(scope).evaluate((el) => el.innerHTML + "|" + [...el.querySelectorAll("input, textarea, select")].map((f) => {
    const i = f as HTMLInputElement;
    return i.type === "checkbox" || i.type === "radio" ? String(i.checked) : i.value;
  }).join(",")).catch(() => "");
}

export function resetResults() {
  fs.mkdirSync(SHOTS, { recursive: true });
}
function append(file: string, row: unknown) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.appendFileSync(file, JSON.stringify(row) + "\n");
}
const slug = (s: string) => s.replace(/^https?:\/\/[^/]+/, "").replace(/[^a-zA-Z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60) || "home";
let shotNo = 0;
async function shot(page: Page, name: string): Promise<string> {
  const file = path.join(SHOTS, `${String(++shotNo).padStart(4, "0")}-${slug(name)}.png`);
  await page.screenshot({ path: file, fullPage: false }).catch(() => undefined);
  return path.relative(path.resolve(HERE, "..", ".."), file).replace(/\\/g, "/");
}

// ------------------------------------------------------------------ what a click must never do on a crawl
// Data-changing actions are skipped and listed ("skipped"), so the owner sees what was not clicked. Sign-out is
// skipped too (the crawl would lose its session).
const DESTRUCTIVE = /\b(delete|remove|deactivate|disable|revoke|disconnect|reject|withdraw|archive|erase|purge|reset|sign ?out|log ?out|send|resend|submit|approve|decline|cancel (the )?(interview|offer|job)|close (job|position)|terminate|unpublish|publish|import|upload|restore|run now|retry all|pay|hire|convert|lock|unlock)\b|हटाएँ|हटाएं|மாற்று|நீக்கு|அனுப்பு|भेजें|लॉग आउट|வெளியேறு/i;

// ------------------------------------------------------------------ page checks
// a loading spinner: a progressbar WITHOUT a value (a determinate bar such as the setup checklist's % is not loading)
const SPIN = '[role="progressbar"]:not([aria-valuenow])';
export async function settle(page: Page, maxMs = 15_000): Promise<boolean> {
  await page.waitForLoadState("domcontentloaded").catch(() => undefined);
  await page.waitForLoadState("networkidle", { timeout: 4_000 }).catch(() => undefined);
  const end = Date.now() + maxMs;
  while (Date.now() < end) {
    const spinning = await page.locator(SPIN).filter({ visible: true }).count().catch(() => 0);
    if (!spinning) return true;
    await page.waitForTimeout(300);
  }
  return false;
}

/** raw translation keys, "undefined", "NaN", "[object Object]" in the visible text */
export function badText(text: string): string[] {
  const out: string[] = [];
  if (/\bundefined\b/.test(text)) out.push('text "undefined"');
  if (/\bNaN\b/.test(text)) out.push('text "NaN"');
  if (/\[object Object\]/.test(text)) out.push('text "[object Object]"');
  for (const m of text.matchAll(/\b[a-z][a-zA-Z0-9]*(?:\.[a-zA-Z0-9_]+){1,6}\b/g)) {
    if (KEYS.has(m[0])) out.push(`raw key "${m[0]}"`);
  }
  return [...new Set(out)].slice(0, 8);
}

// English words left on a Hindi / Tamil page (product names, codes and sample data are allowed)
const ENGLISH_OK = /^(AI|HR|HRMS|BGV|CTD|PDF|CSV|XLSX|Excel|Word|INR|USD|Rs|ID|OTP|URL|API|SMTP|IMAP|OAuth|Google|Microsoft|Outlook|Gmail|Zoom|Teams|Meet|DocuSign|Claude|Anthropic|Bedrock|AWS|Slack|LinkedIn|Naukri|Indeed|WhatsApp|GIF|PNG|JPG|SVG|JSON|CIN|GST|PAN|UAN|PF|ESI|TDS|CTC|LPA|JD|KPI|OKR|SLA|MCP|SSO|SAML|JWT|DPDP|GDPR|E2E|Sandbox|CTD Techs|am|pm|AM|PM|km)$/;
export function englishWords(text: string): string[] {
  const words = text
    .replace(/\S+@\S+/g, " ")
    .replace(/https?:\/\/\S+/g, " ")
    .match(/\b[A-Za-z][A-Za-z'-]{2,}\b/g) ?? [];
  return [...new Set(words.filter((w) => !ENGLISH_OK.test(w) && !/^[A-Z0-9-]+$/.test(w)))];
}

async function heading(page: Page): Promise<string> {
  for (const sel of ["#main-content h1", "#main-content h2", "h1", "h2"]) {
    const h = page.locator(sel).filter({ visible: true }).first();
    if (await h.count()) return ((await h.innerText().catch(() => "")) || "").trim().slice(0, 120);
  }
  return "";
}
async function mainText(page: Page): Promise<string> {
  const main = page.locator("#main-content");
  const el = (await main.count()) ? main : page.locator("body");
  return (await el.innerText({ timeout: 3_000 }).catch(() => "")) || "";
}

export async function openPage(page: Page, take: () => Problem[], o: { area: string; role: Role; locale: Locale; url: string; english?: boolean; phone?: boolean }): Promise<PageRow> {
  take();
  const detail: string[] = [];
  const resp = await page.goto(o.url).catch((e) => (detail.push(`navigation failed: ${String(e).slice(0, 120)}`), null));
  if (resp && resp.status() >= 400) detail.push(`HTTP ${resp.status()}`);
  if (!(await settle(page))) detail.push("spinner still running after 15 s");
  const text = await mainText(page);
  if (text.trim().length < 15) detail.push("blank screen");
  if (/Something went wrong|Page not found|could not be found/i.test(text)) detail.push(`shows: ${text.match(/Something went wrong|Page not found|could not be found/i)![0]}`);
  detail.push(...badText(text));
  const problems = take().filter((p) => !(p.kind === "api_error" && /^40[13] /.test(p.text) && o.role === "signed_out"));
  const row: PageRow = { area: o.area, role: o.role, locale: o.locale, url: o.url, landed: page.url().replace(/^https?:\/\/[^/]+/, ""), result: "OK",
    heading: await heading(page), detail, problems };
  if (o.english && o.locale !== "en") {
    row.english = englishWords(text).slice(0, 40);
    if (row.english.length) detail.push(`${row.english.length} English words left`);
  }
  if (o.phone) {
    row.overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    if (row.overflow > 1) detail.push(`scrolls sideways by ${row.overflow}px`);
  }
  const serious = problems.some((p) => p.kind === "page_error" || /^5\d\d /.test(p.text)) || detail.some((d) => !/English words/.test(d));
  row.result = serious ? "error" : detail.length || problems.length ? "check" : "OK";
  if (row.result !== "OK") row.screenshot = await shot(page, `${o.role}-${o.locale}-${o.url}`);
  append(PAGES, row);
  return row;
}

// ------------------------------------------------------------------ expected destinations
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9ऀ-෿ ]+/g, " ").replace(/\s+/g, " ").trim();
const STOP = new Set("a an the and or of to for on in your you my our all open go view see set up manage edit change here this page more new add".split(" "));
const words = (s: string) => norm(s).split(" ").filter((w) => w.length > 2 && !STOP.has(w));
function routeMatch(pattern: string, url: string) {
  const re = new RegExp("^" + pattern.split(/[?#]/)[0].replace(/:[A-Za-z]+/g, "[^/]+") + "/?$");
  return re.test(url.split(/[?#]/)[0]);
}
/** where a label is expected to go (from the route map), or null when the map doesn't know the label */
export function expectedFor(label: string): string[] | null {
  const n = norm(label);
  if (!n || !words(label).length) return null; // "Open", "Read", "Set up": the card around it says where it goes
  const out = new Set<string>();
  for (const m of MAP.menu) if (norm(m.label) === n) out.add(m.path);
  for (const s of MAP.settings) if (norm(s.heading) === n) out.add(s.path);
  for (const l of MAP.links) if (l.label && norm(l.label) === n) out.add(l.target);
  return out.size ? [...out] : null;
}
/** Settings page the URL is on, with its words (heading, category, keywords) */
function settingsPageOf(url: string) {
  const p = url.split(/[?#]/)[0];
  return MAP.settings.find((s) => s.path === p);
}

// ------------------------------------------------------------------ clicking
interface Target { kind: string; name: string; nth: number; context: string; inRow: boolean; current: boolean }

async function targets(page: Page, scope: string): Promise<Target[]> {
  return page.evaluate((scopeSel) => {
    const root = document.querySelector(scopeSel) ?? document.body;
    const sel = 'button, a[href], [role="tab"], [role="button"], [role="combobox"], [role="menuitem"], [role="link"], select, [role="switch"]';
    const seen = new Map<string, number>();
    const out: { kind: string; name: string; nth: number; context: string; inRow: boolean; current: boolean }[] = [];
    const visible = (el: Element) => {
      const r = (el as HTMLElement).getBoundingClientRect();
      const st = getComputedStyle(el as HTMLElement);
      return r.width > 0 && r.height > 0 && st.visibility !== "hidden" && st.display !== "none";
    };
    for (const el of Array.from(root.querySelectorAll(sel))) {
      if (!visible(el) || (el as HTMLButtonElement).disabled || el.getAttribute("aria-disabled") === "true") continue;
      if (el.closest('[aria-hidden="true"]')) continue;
      // a chip whose only action is its little "x" (remove) is a label: MUI still marks it role=button
      if (el.classList.contains("MuiChip-deletable") && !el.classList.contains("MuiChip-clickable")) continue;
      const role = el.getAttribute("role") || (el.tagName === "A" ? "link" : el.tagName === "SELECT" ? "combobox" : "button");
      const name = (el.getAttribute("aria-label") || (el as HTMLElement).innerText || el.getAttribute("title") || "").replace(/\s+/g, " ").trim().slice(0, 80);
      if (!name) continue;
      const key = `${role}|${name}`;
      const nth = seen.get(key) ?? 0;
      seen.set(key, nth + 1);
      // context: the heading of the card / section the element sits in (for "Open"-style buttons)
      let context = "";
      for (let p: Element | null = el.parentElement; p && p !== root && !context; p = p.parentElement) {
        const h = p.querySelector('h1, h2, h3, h4, h5, h6, [class*="MuiTypography-subtitle"], p[style*="font-weight"], [class*="MuiCardHeader-title"]');
        const firstText = (p as HTMLElement).innerText?.split("\n").map((s) => s.trim()).find((s) => s && s !== name);
        if (/MuiCard-root|MuiPaper-root|MuiListItem-root|MuiAccordion-root/.test((p as HTMLElement).className || "")) context = (h as HTMLElement | null)?.innerText?.trim() || firstText || "";
      }
      const inRow = Boolean(el.closest('tr, [role="row"], .MuiDataGrid-row'));
      const href = el.tagName === "A" ? new URL((el as HTMLAnchorElement).href, location.href) : null;
      const current = el.getAttribute("aria-selected") === "true" || Boolean(el.getAttribute("aria-current")) ||
        /Mui-selected/.test((el as HTMLElement).className || "") || Boolean(href && href.origin === location.origin && href.pathname === location.pathname);
      out.push({ kind: role, name, nth, context: context.replace(/\s+/g, " ").slice(0, 80), inRow, current });
    }
    return out;
  }, scope);
}

function locate(page: Page, t: Target, scope: string): Locator {
  const role = (["button", "link", "tab", "combobox", "menuitem", "switch"].includes(t.kind) ? t.kind : "button") as "button";
  // inside the same part of the page the targets were collected from (and numbered in): the audit log's
  // "Candidates" chip is not the menu's "Candidates"
  return page.locator(scope).getByRole(role, { name: t.name, exact: true }).nth(t.nth);
}

async function openOverlays(page: Page) {
  return {
    dialog: await page.locator('[role="dialog"], [role="alertdialog"]').filter({ visible: true }).count(),
    menu: await page.locator('[role="menu"]').filter({ visible: true }).count(),
    listbox: await page.locator('[role="listbox"]').filter({ visible: true }).count(),
  };
}
async function closeOverlays(page: Page) {
  for (let i = 0; i < 3; i++) {
    const o = await openOverlays(page);
    if (!o.dialog && !o.menu && !o.listbox) return;
    await page.keyboard.press("Escape").catch(() => undefined);
    await page.waitForTimeout(250);
  }
  // a dialog that ignores Escape: try its Cancel / Close button
  const close = page.locator('[role="dialog"]').filter({ visible: true }).getByRole("button", { name: /cancel|close|रद्द|बंद|ரத்து|மூடு/i }).first();
  if (await close.count()) await close.click({ timeout: 2_000 }).catch(() => undefined);
}

/** click every element on the page at `url` once; dropdowns: pick each option (up to 8); dialogs: open, look, close */
export async function clickAll(page: Page, take: () => Problem[], o: { area: string; role: Role; locale: Locale; url: string; max?: number }) {
  const back = async () => {
    if (page.url().replace(/^https?:\/\/[^/]+/, "") !== o.url) await page.goto(o.url).catch(() => undefined);
    await closeOverlays(page);
    await settle(page, 8_000);
  };
  await back();
  const scope = (await page.locator("#main-content").count()) ? "#main-content" : "body";
  const list = (await targets(page, scope)).slice(0, o.max ?? 80);
  const pageHeading = await heading(page);
  for (const t of list) {
    const row: ClickRow = { area: o.area, role: o.role, locale: o.locale, page: o.url, element: t.name, kind: t.kind, context: t.context, result: "OK", went_to: o.url };
    if (t.kind === "combobox" && t.inRow) {
      append(CLICKS, { ...row, result: "skipped", detail: "dropdown inside a row saves that row's data when picked - not clicked" });
      continue;
    }
    if (DESTRUCTIVE.test(t.name)) {
      append(CLICKS, { ...row, result: "skipped", detail: "changes data - not clicked on the crawl" });
      continue;
    }
    try {
      await back();
      const el = locate(page, t, scope);
      if (!(await el.count()) || !(await el.isVisible())) {
        append(CLICKS, { ...row, result: "skipped", detail: "not on the page after reload" });
        continue;
      }
      if (!(await el.isEnabled().catch(() => true))) {
        // greyed out right now, usually by an earlier click on this page (Save waits for a valid change, "Move up" on
        // the first row) - the button is behaving, not broken
        append(CLICKS, { ...row, result: "skipped", detail: "greyed out at this moment (by an earlier click on this page)" });
        continue;
      }
      take();
      const beforeHtml = await snapshot(page, scope);
      let requests = 0;
      const onReq = (r: { url: () => string }) => { if (/\/api\//.test(r.url())) requests++; };
      page.on("request", onReq);
      const popup = page.context().waitForEvent("page", { timeout: 1_500 }).catch(() => null);
      await el.click({ timeout: 5_000 });
      await page.waitForTimeout(600);
      const newTab = await popup;
      await settle(page, 15_000);
      page.off("request", onReq);
      const overlays = await openOverlays(page);
      const now = page.url().replace(/^https?:\/\/[^/]+/, "");
      row.went_to = newTab ? `new tab: ${newTab.url()}` : now;
      if (newTab) await newTab.close().catch(() => undefined);

      // dropdown / menu: pick each option once
      if (overlays.listbox || overlays.menu) {
        const optRole = overlays.listbox ? "option" : "menuitem";
        // a menu row holding a text box ("Save current as ...") is a form, not an option to pick
        const names = (await page.locator(`[role="${optRole}"]:not([aria-disabled="true"]):not(.Mui-disabled):not(:has(input, textarea))`).filter({ visible: true }).allInnerTexts()).map((s) => s.trim()).filter(Boolean).slice(0, 8);
        row.detail = `${optRole === "option" ? "dropdown" : "menu"}: ${names.length} options`;
        const optProblems: string[] = [];
        for (const [i, name] of names.entries()) {
          if (DESTRUCTIVE.test(name)) continue;
          if (i > 0) {
            await back();
            if (!(await locate(page, t, scope).count())) break;
            await locate(page, t, scope).click({ timeout: 5_000 }).catch(() => undefined);
            await page.waitForTimeout(300);
          }
          const opt = page.locator(`[role="${optRole}"]`).filter({ visible: true }).filter({ hasText: name }).first();
          if (!(await opt.count())) continue;
          await opt.click({ timeout: 3_000 }).catch((e) => optProblems.push(`${name}: ${String(e).slice(0, 80)}`));
          await settle(page, 15_000);
          const p = take();
          if (p.some((x) => x.kind === "page_error" || /^5\d\d /.test(x.text))) optProblems.push(`${name}: ${p.map((x) => x.text).join("; ").slice(0, 160)}`);
          const url2 = page.url().replace(/^https?:\/\/[^/]+/, "");
          if (url2 !== o.url && optRole === "menuitem") {
            const exp = expectedFor(name);
            if (exp && !exp.some((e) => routeMatch(e, url2))) optProblems.push(`menu "${name}" went to ${url2}, expected ${exp.join(" / ")}`);
          }
          await closeOverlays(page);
        }
        if (optProblems.length) {
          row.result = "error";
          row.detail += ` - ${optProblems.join(" | ")}`;
          row.screenshot = await shot(page, `${o.role}-${o.url}-${t.name}`);
        }
        append(CLICKS, row);
        continue;
      }

      const problems = take();
      const serious = problems.filter((p) => p.kind === "page_error" || p.kind === "console_error" || /^5\d\d /.test(p.text));
      const after = await heading(page);
      if (now !== o.url) {
        // went somewhere: is it where the label says?
        const exp = expectedFor(t.name);
        const sp = settingsPageOf(now);
        if (exp && !exp.some((e) => routeMatch(e, now))) {
          row.result = "wrong_page";
          row.expected = exp.join(" / ");
        } else if (!exp && t.context && sp) {
          // an "Open"-style button inside a card: the Settings page it opens must share a word with the card
          const ctx = [...words(t.context), ...words(t.name)];
          const dest = new Set([...words(sp.heading), ...words(sp.keywords), ...words(sp.category)]);
          if (ctx.length && !ctx.some((w) => dest.has(w) || [...dest].some((d) => d.startsWith(w.slice(0, 5))))) {
            row.result = "wrong_page";
            row.expected = `a page about "${t.context}"`;
            row.detail = `landed on "${sp.category} > ${sp.heading}"`;
          }
        }
        if (/Page not found|could not be found/i.test(await mainText(page))) {
          row.result = "wrong_page";
          row.detail = "Page not found";
        }
        row.detail = row.detail ?? (after ? `page: ${after}` : undefined);
      } else if (overlays.dialog) {
        const title = await page.locator('[role="dialog"] h2, [role="alertdialog"] h2').filter({ visible: true }).first().innerText().catch(() => "");
        row.detail = `opened dialog${title ? `: ${title.trim().slice(0, 60)}` : ""}`;
        const bad = badText(await page.locator('[role="dialog"]').filter({ visible: true }).first().innerText().catch(() => ""));
        if (bad.length) {
          row.result = "error";
          row.detail += ` - ${bad.join(", ")}`;
        }
        await closeOverlays(page);
        if ((await openOverlays(page)).dialog) {
          row.result = "error";
          row.detail += " - dialog would not close (Escape / Cancel)";
        }
      } else {
        const afterHtml = await snapshot(page, scope);
        const changed = afterHtml !== beforeHtml || requests > 0 || after !== pageHeading || Boolean(newTab);
        if (!changed && t.current) row.detail = "already on this page";
        else if (!changed && t.kind !== "switch") {
          row.result = "dead";
          row.detail = "nothing happened (no page, dialog, menu, request or change)";
        }
      }
      if (serious.length) {
        row.result = "error";
        row.problems = serious;
      } else if (problems.length) row.problems = problems;
      if (row.result !== "OK") row.screenshot = await shot(page, `${o.role}-${o.url}-${t.name}`);
    } catch (e) {
      row.result = "error";
      row.detail = `click failed: ${String(e).split("\n")[0].slice(0, 160)}`;
      row.screenshot = await shot(page, `${o.role}-${o.url}-${t.name}`);
    }
    append(CLICKS, row);
  }
  await back();
}
