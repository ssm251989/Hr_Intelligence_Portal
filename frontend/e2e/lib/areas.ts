// Part 34.2a: which pages belong to which menu area, and which pages each role really has in its menu
// (written by menu.spec.ts to e2e/results/menu-<role>.json).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { MAP } from "./crawl";
import type { Role } from "./session";

const HERE = path.dirname(fileURLToPath(import.meta.url)); // ES module: no __dirname

export type Area = "today" | "hiring" | "people" | "insights" | "admin";
export const AREAS: Area[] = ["today", "hiring", "people", "insights", "admin"];

const sectionOf = (p: string) => "/" + (p.split(/[?#]/)[0].split("/").filter(Boolean)[0] ?? "");
const GROUP: Record<string, Area> = {};
for (const m of MAP.menu) {
  if (m.area === "menu" && (m as { group?: string }).group) GROUP[sectionOf(m.path)] ??= (m as { group?: string }).group as Area;
}
GROUP["/"] = "today";
GROUP["/me"] = "today";
GROUP["/reports"] = "insights";
GROUP["/autopilot"] = "insights";
GROUP["/performance"] = "people";
GROUP["/helpdesk"] = "people";
GROUP["/assets"] = "people";
GROUP["/exits"] = "people";

export function areaOf(p: string): Area {
  return GROUP[sectionOf(p)] ?? "admin";
}

const RESULTS = path.resolve(HERE, "..", "results");
export const menuFile = (role: Role) => path.join(RESULTS, `menu-${role}.json`);

/** the role's pages in `area`: what the menu walk found; if it has not run yet, the route map's menu */
export function pagesFor(role: Role, area: Area): string[] {
  const f = menuFile(role);
  const all: string[] = fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf-8")).pages : MAP.menu.map((m) => m.path);
  return [...new Set(all.filter((p) => areaOf(p) === area))];
}
