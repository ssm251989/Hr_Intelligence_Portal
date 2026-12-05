// Part 34.2f: e2e/results/{pages,clicks}.jsonl -> docs/ui/PART34_CLICK_REPORT.md (totals first, then every failure,
// then every element). Run after the crawl:  node e2e/tools/report.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WEB = path.resolve(HERE, "..", "..");
const RES = path.join(WEB, "e2e", "results");
const read = (f) => (fs.existsSync(path.join(RES, f)) ? fs.readFileSync(path.join(RES, f), "utf-8").split("\n").filter(Boolean).map((l) => JSON.parse(l)) : []);
const pages = read("pages.jsonl");
const clicks = read("clicks.jsonl");
// the repo is public: an address after "Connect Google / LinkedIn" carries the company's app id and one-time codes
const safeUrl = (u) => u.replace(/\?.*\b(client_id|token|code|code_challenge|state|access_token)=.*/i, "?(sign-in details removed)");
const esc = (s) => safeUrl(String(s ?? "")).replace(/\|/g, "\\|").replace(/\n/g, " ");
const RESULT = { OK: "OK", wrong_page: "wrong page", error: "error", dead: "dead", skipped: "skipped", check: "check" };
const count = (rows, key) => rows.reduce((m, r) => ((m[r[key]] = (m[r[key]] ?? 0) + 1), m), {});
const line = (o) => Object.entries(o).sort().map(([k, v]) => `${RESULT[k] ?? k}: ${v}`).join(" · ");
const probs = (r) => [...(r.detail ? (Array.isArray(r.detail) ? r.detail : [r.detail]) : []), ...(r.problems ?? []).map((p) => `${p.kind}: ${p.text}`)].join("; ");
const shot = (r) => (r.screenshot ? `[shot](../../frontend/${r.screenshot.replace(/^frontend\//, "")})` : "");

const md = [];
md.push("# Part 34 - click report", "");
md.push(`Built by \`node e2e/tools/report.mjs\` from the last crawl (${new Date().toISOString().slice(0, 16).replace("T", " ")}).`);
md.push("Company: ctd-techs-sandbox. Screenshots are in frontend/e2e/results/shots on the machine that ran the crawl (not committed). Results: OK / wrong page (landed somewhere its label does not say) / error (page error, console error,");
md.push("5xx, bad text) / dead (nothing happened) / skipped (changes data - not clicked) / check (4xx call or English words left - read it).", "");
md.push("## Totals", "");
md.push(`- Pages opened: ${pages.length} - ${line(count(pages, "result"))}`);
md.push(`- Elements clicked: ${clicks.length} - ${line(count(clicks, "result"))}`);
const byArea = {};
for (const r of [...pages.map((p) => ({ ...p, _t: "page" })), ...clicks.map((c) => ({ ...c, _t: "click" }))]) {
  const a = (byArea[r.area] ??= { pages: 0, clicks: 0, bad: 0 });
  a[r._t === "page" ? "pages" : "clicks"]++;
  if (!["OK", "skipped", "check"].includes(r.result)) a.bad++;
}
md.push("", "| Area | Pages | Elements | Failures |", "|---|---|---|---|");
for (const [a, v] of Object.entries(byArea).sort()) md.push(`| ${a} | ${v.pages} | ${v.clicks} | ${v.bad} |`);

// Part 34.3: counts before / after and the failures left on purpose, each with its reason (kept by hand)
const REMAINING = path.join(WEB, "e2e", "remaining.md");
if (fs.existsSync(REMAINING)) md.push("", fs.readFileSync(REMAINING, "utf-8").trim());

const failPages = pages.filter((p) => p.result === "error");
const failClicks = clicks.filter((c) => ["wrong_page", "error", "dead"].includes(c.result));
md.push("", `## Failures (${failPages.length + failClicks.length})`, "");
md.push("| Page | Element | Role | Lang | Result | Went to | Expected | Detail | Screenshot |", "|---|---|---|---|---|---|---|---|---|");
for (const p of failPages) md.push(`| ${esc(p.url)} | (page) | ${p.role} | ${p.locale} | ${RESULT[p.result]} | ${esc(p.landed)} | | ${esc(probs(p)).slice(0, 300)} | ${shot(p)} |`);
for (const c of failClicks) md.push(`| ${esc(c.page)} | ${esc(c.element)}${c.context ? ` (in "${esc(c.context)}")` : ""} | ${c.role} | ${c.locale} | ${RESULT[c.result]} | ${esc(c.went_to)} | ${esc(c.expected)} | ${esc(probs(c)).slice(0, 300)} | ${shot(c)} |`);

const checks = [...pages.filter((p) => p.result === "check"), ...clicks.filter((c) => c.result === "check")];
md.push("", `## To read (${checks.length}) - 4xx calls, English words on Hindi / Tamil pages`, "");
md.push("| Page | Role | Lang | Detail |", "|---|---|---|---|");
for (const p of checks) md.push(`| ${esc(p.url ?? p.page)} | ${p.role} | ${p.locale} | ${esc(probs(p)).slice(0, 300)}${p.english?.length ? ` - ${esc(p.english.slice(0, 15).join(", "))}` : ""} |`);

md.push("", "## Every element", "", "| Area | Page | Element | Role | Result | Went to / opened |", "|---|---|---|---|---|---|");
for (const c of clicks) md.push(`| ${c.area} | ${esc(c.page)} | ${esc(c.element)} | ${c.role} | ${RESULT[c.result]} | ${esc(c.went_to === c.page ? c.detail ?? "" : c.went_to)} |`);
md.push("", "## Every page", "", "| Area | Page | Role | Lang | Result | Heading |", "|---|---|---|---|---|---|");
for (const p of pages) md.push(`| ${p.area} | ${esc(p.url)} | ${p.role} | ${p.locale} | ${RESULT[p.result]} | ${esc(p.heading)} |`);
const out = path.resolve(WEB, "..", "docs", "ui", "PART34_CLICK_REPORT.md");
fs.writeFileSync(out, md.join("\n") + "\n");
console.log(`report: ${pages.length} pages, ${clicks.length} elements, ${failPages.length + failClicks.length} failures -> ${out}`);
