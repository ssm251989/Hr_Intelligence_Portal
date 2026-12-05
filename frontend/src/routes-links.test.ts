// Part 34.3: every in-app link written in the code must lead to a page the router knows. The crawl found
// "My profile > My interviews" going to /my-interviews ("Page not found"; the page is /interviews/my).
import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";

const SRC = path.resolve(__dirname);
const files = (dir: string): string[] =>
  fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) return files(p);
    return /\.tsx?$/.test(e.name) && !/\.test\.tsx?$/.test(e.name) ? [p] : [];
  });

const app = fs.readFileSync(path.join(SRC, "App.tsx"), "utf-8");
// absolute paths, the relative children of /careers (":id", "privacy"), and the home page (an index route)
const routes = [
  "/",
  ...[...app.matchAll(/<Route\s+path="([^"]+)"/g)]
    .map((m) => m[1])
    .filter((p) => p !== "*")
    .map((p) => (p.startsWith("/") ? p : `/careers/${p}`)),
];
const toRegex = (p: string) => new RegExp("^" + p.replace(/\/\*$/, "(/.*)?").replace(/:[A-Za-z_]+/g, "[^/]+") + "/?$");
const known = routes.map(toRegex);

// literal in-app paths: to="/x", href="/x", navigate("/x"); a ${...} in a template literal stands for one segment
const PATH = String.raw`(\/[A-Za-z0-9_\-/]*(?:\$\{[^}]*\}[A-Za-z0-9_\-/]*)*)`;
const LINK = new RegExp(String.raw`\b(?:to|href)=\{?["'` + "`" + String.raw`]` + PATH + String.raw`|navigate\(\s*["'` + "`" + String.raw`]` + PATH, "g");

describe("in-app links", () => {
  it("all go to a page the router knows", () => {
    const bad: string[] = [];
    for (const f of files(SRC)) {
      const text = fs.readFileSync(f, "utf-8");
      for (const m of text.matchAll(LINK)) {
        const p = (m[1] ?? m[2]).replace(/\$\{[^}]*\}/g, "x").replace(/\/$/, "") || "/";
        if (/^\/(api|auth|integrations|public|static|assets|uploads)\b/.test(p)) continue;
        if (!known.some((re) => re.test(p))) bad.push(`${path.relative(SRC, f)}: ${p}`);
      }
    }
    expect(bad).toEqual([]);
  });

  // "Set up templates" / "Set up positions" / "Set up online signing" opened the Settings home, where people had to
  // hunt for the page. Only the menu and the Settings pages themselves ("All settings") may open the home.
  it("outside the menu and Settings, a link into Settings opens the page that does the job", () => {
    const bad: string[] = [];
    for (const f of files(SRC)) {
      const rel = path.relative(SRC, f).replace(/\\/g, "/");
      if (/^(layout|pages\/settings)\//.test(rel)) continue;
      const text = fs.readFileSync(f, "utf-8");
      for (const m of text.matchAll(LINK)) if ((m[1] ?? m[2]).replace(/\/$/, "") === "/settings") bad.push(rel);
    }
    expect(bad).toEqual([]);
  });
});
