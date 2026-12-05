// Part 34.2c: label -> expected page, generated from the code (no running app needed).
//
//   node e2e/tools/route-map.mjs            (from frontend/)
//
// Reads: the menu (backend app/platform/modules.py NavItem + src/layout/navConfig.ts NAV_CHILDREN), the Settings
// catalog (src/settings/catalog.tsx: CATEGORIES + LEGACY), the router (src/App.tsx) and every `to=` / `href=` /
// navigate() / go() in src/**/*.tsx with the text of the element around it (t("key") resolved to English).
// Writes: e2e/route-map.json (the crawler's expected destinations) and docs/ui/PART34_ROUTE_MAP.md.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import ts from "typescript";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WEB = path.resolve(HERE, "..", "..");
const ROOT = path.resolve(WEB, "..");
const SRC = path.join(WEB, "src");
const rel = (p) => path.relative(ROOT, p).replace(/\\/g, "/");

function parse(file) {
  return ts.createSourceFile(file, fs.readFileSync(file, "utf-8"), ts.ScriptTarget.Latest, true, file.endsWith("x") ? ts.ScriptKind.TSX : ts.ScriptKind.TS);
}
function walk(node, fn) {
  fn(node);
  ts.forEachChild(node, (c) => walk(c, fn));
}
function* files(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) yield* files(p);
    else if (/\.tsx?$/.test(e.name) && !/\.test\.tsx?$/.test(e.name)) yield p;
  }
}
const str = (n) => (n && (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) ? n.text : null);
/** `/x/${id}` -> "/x/:id" so a template still maps to a route */
function pathOf(n) {
  if (!n) return null;
  if (ts.isJsxExpression(n)) return pathOf(n.expression);
  if (ts.isParenthesizedExpression(n)) return pathOf(n.expression);
  const s = str(n);
  if (s != null) return s;
  if (ts.isTemplateExpression(n)) return n.head.text + n.templateSpans.map((s) => ":param" + s.literal.text).join("");
  return null;
}

// ---------------------------------------------------------------- English texts
const EN = {};
for (const f of [path.join(SRC, "i18n", "en.ts"), ...fs.readdirSync(path.join(SRC, "i18n", "pages")).map((n) => path.join(SRC, "i18n", "pages", n))]) {
  if (!/\.ts$/.test(f) || /\.test\.ts$/.test(f)) continue;
  walk(parse(f), (n) => {
    if (ts.isVariableDeclaration(n) && n.name.getText() === "en" && n.initializer) {
      let init = n.initializer;
      while (ts.isAsExpression(init) || ts.isSatisfiesExpression?.(init)) init = init.expression;
      if (!ts.isObjectLiteralExpression(init)) return;
      for (const p of init.properties) {
        if (ts.isPropertyAssignment(p)) {
          const k = str(p.name) ?? p.name.getText();
          const v = str(p.initializer);
          if (v != null) EN[k] = v;
        }
      }
    }
  });
}
const en = (key) => EN[key] ?? key;

// ---------------------------------------------------------------- router
const routes = []; // {path, component}
{
  const app = parse(path.join(SRC, "App.tsx"));
  const stack = [];
  const visit = (n) => {
    if ((ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n)) && (ts.isJsxElement(n) ? n.openingElement : n).tagName.getText() === "Route") {
      const attrs = (ts.isJsxElement(n) ? n.openingElement : n).attributes.properties;
      const get = (name) => attrs.find((a) => ts.isJsxAttribute(a) && a.name.getText() === name);
      const p = get("path") ? pathOf(get("path").initializer) : get("index") ? "" : null;
      const el = get("element")?.initializer?.getText().replace(/^\{|\}$/g, "").trim() ?? "";
      const parent = stack.length ? stack[stack.length - 1] : "";
      const full = p == null ? parent : p.startsWith("/") ? p : `${parent.replace(/\/$/, "")}/${p}`.replace(/\/+$/, "") || "/";
      if (p != null) routes.push({ path: full || "/", element: el.replace(/\s+/g, " ").slice(0, 90) });
      stack.push(full);
      ts.forEachChild(n, visit);
      stack.pop();
      return;
    }
    ts.forEachChild(n, visit);
  };
  visit(app);
}
// React Router ranks static segments above :params ("/careers/privacy" before "/careers/:id")
const routeRe = routes.map((r) => ({ ...r, re: new RegExp("^" + r.path.replace(/:[A-Za-z]+/g, "[^/]+") + "/?$"), params: (r.path.match(/:/g) || []).length }))
  .sort((a, b) => a.params - b.params);
const routeFor = (p) => {
  if (p == null) return null;
  const clean = p.split(/[?#]/)[0] || "/";
  return routeRe.find((r) => r.path !== "*" && r.re.test(clean))?.path ?? (/^\/[a-z]/.test(clean) ? "*" : null);
};

// ---------------------------------------------------------------- menu
const menu = [];
{
  const mods = fs.readFileSync(path.join(ROOT, "backend", "app", "platform", "modules.py"), "utf-8");
  for (const m of mods.matchAll(/NavItem\("([^"]+)",\s*"([^"]+)"(?:,\s*"([^"]+)")?([^)]*)\)/g)) {
    const anyOf = /any_of=\(([^)]*)/.exec(m[4])?.[1]?.replace(/"/g, "").trim();
    // the NavItem( ... ) call up to its closing bracket (any_of=(...) holds brackets of its own)
    const call = /^NavItem\((?:[^()]|\([^()]*\))*\)/.exec(mods.slice(m.index))?.[0] ?? m[0];
    const group = /group="([a-z]+)"/.exec(call)?.[1] ?? "";
    menu.push({ area: "menu", group, label_key: m[1], label: en(m[1]), path: m[2], permission: m[3] ?? anyOf ?? "", source: "backend/app/platform/modules.py" });
  }
  walk(parse(path.join(SRC, "layout", "navConfig.ts")), (n) => {
    if (ts.isPropertyAssignment(n) && ts.isArrayLiteralExpression(n.initializer) && str(n.name)?.startsWith("/")) {
      for (const el of n.initializer.elements) {
        if (!ts.isObjectLiteralExpression(el)) continue;
        const prop = (k) => str(el.properties.find((p) => p.name?.getText() === k)?.initializer);
        menu.push({ area: `submenu ${str(n.name)}`, group: "", label_key: prop("labelKey"), label: en(prop("labelKey")), path: prop("path"),
          permission: prop("permission") ?? "", source: "frontend/src/layout/navConfig.ts" });
      }
    }
  });
}

// ---------------------------------------------------------------- settings catalog
const settings = [];
const legacy = {};
{
  const cat = parse(path.join(SRC, "settings", "catalog.tsx"));
  walk(cat, (n) => {
    if (ts.isVariableDeclaration(n) && n.name.getText() === "LEGACY" && n.initializer && ts.isObjectLiteralExpression(n.initializer)) {
      for (const p of n.initializer.properties) if (ts.isPropertyAssignment(p)) legacy[str(p.name) ?? p.name.getText()] = str(p.initializer);
    }
    if (ts.isVariableDeclaration(n) && n.name.getText() === "CATEGORIES" && n.initializer && ts.isArrayLiteralExpression(n.initializer)) {
      for (const c of n.initializer.elements) {
        const cid = str(c.properties.find((p) => p.name?.getText() === "id").initializer);
        const pages = c.properties.find((p) => p.name?.getText() === "pages").initializer;
        for (const pg of pages.elements) {
          const prop = (k) => pg.properties.find((p) => p.name?.getText() === k);
          const pid = str(prop("id").initializer);
          settings.push({ area: `settings ${cid}`, label_key: `settingsHome.page.${cid}.${pid}`, label: en(`settingsHome.page.${cid}.${pid}`),
            path: `/settings/${cid}/${pid}`, heading: en(`settingsHome.page.${cid}.${pid}`), category: en(`settingsHome.cat.${cid}`),
            keywords: str(prop("keywords")?.initializer) ?? "", visible: prop("visible")?.initializer.getText() ?? "", module: str(prop("module")?.initializer) ?? "", advanced: prop("advanced")?.initializer.getText() === "true" });
        }
      }
    }
  });
}

// ---------------------------------------------------------------- buttons / links in the code
function textOf(node) {
  // the visible text of a JSX element: JsxText, t("key") / tr("key"), string children; also label= / title= / aria-label=
  const parts = [];
  const visit = (n) => {
    if (ts.isJsxText(n)) {
      const s = n.text.replace(/\s+/g, " ").trim();
      if (s) parts.push(s);
    } else if (ts.isCallExpression(n) && /^(t|tr|translate)$/.test(n.expression.getText()) && str(n.arguments[0])) {
      parts.push(en(str(n.arguments[0])));
      return;
    } else if (ts.isJsxExpression(n) && n.expression && str(n.expression)) {
      parts.push(str(n.expression));
      return;
    }
    ts.forEachChild(n, visit);
  };
  if (ts.isJsxElement(node)) node.children.forEach(visit);
  const opening = ts.isJsxElement(node) ? node.openingElement : ts.isJsxSelfClosingElement(node) ? node : null;
  if (!parts.length && opening) {
    for (const a of opening.attributes.properties) {
      if (ts.isJsxAttribute(a) && ["label", "title", "aria-label", "primary"].includes(a.name.getText()) && a.initializer) visit(a.initializer);
    }
  }
  return parts.join(" ").replace(/\s+/g, " ").trim().slice(0, 80);
}
function enclosingJsx(n) {
  for (let p = n.parent; p; p = p.parent) if (ts.isJsxElement(p) || ts.isJsxSelfClosingElement(p)) {
    const tag = (ts.isJsxElement(p) ? p.openingElement : p).tagName.getText();
    if (/Button|Link|MenuItem|Tab|Card|ListItem|Chip|Fab|IconButton|a$|Action/.test(tag)) return p;
  }
  for (let p = n.parent; p; p = p.parent) if (ts.isJsxElement(p) || ts.isJsxSelfClosingElement(p)) return p;
  return null;
}
const links = [];
for (const f of files(SRC)) {
  if (/[\\/](i18n|test)[\\/]/.test(f)) continue;
  const sf = parse(f);
  const line = (n) => sf.getLineAndCharacterOfPosition(n.getStart()).line + 1;
  walk(sf, (n) => {
    let target = null, kind = null, el = null;
    if (ts.isJsxAttribute(n) && ["to", "href"].includes(n.name.getText()) && n.initializer) {
      target = pathOf(n.initializer);
      kind = n.name.getText();
      el = n.parent.parent; // JsxAttributes -> opening / self-closing
      if (ts.isJsxOpeningElement(el)) el = el.parent;
    } else if (ts.isCallExpression(n) && /^(navigate|nav|go)$/.test(n.expression.getText()) && n.arguments.length) {
      target = pathOf(n.arguments[0]);
      kind = n.expression.getText();
      if (kind === "go" && target && !target.startsWith("/")) {
        // Settings' go("company/media") / go("branding"); any other go("x") is a local helper, not a page
        if (!(target in legacy) && !/^[a-z-]+\/[a-z-]+$/.test(target)) return;
        target = `/settings/${legacy[target] ?? target}`;
      }
      el = enclosingJsx(n);
    }
    if (target == null || !/^\/(?!\/)/.test(target)) return; // only in-app paths
    links.push({ file: rel(f), line: line(n), kind, label: el ? textOf(el) : "", target, route: routeFor(target) });
  });
}

// ---------------------------------------------------------------- tours (the crawler marks them all seen)
const tours = new Set();
for (const f of files(SRC)) {
  const src = fs.readFileSync(f, "utf-8");
  for (const m of src.matchAll(/tourKey[=:]\s*\{?\s*"([a-z0-9_.-]+)"/g)) tours.add(m[1]);
  if (/ModuleTour\.tsx$/.test(f)) for (const m of src.matchAll(/\bid:\s*"([a-z0-9_.-]+)"/g)) tours.add(m[1]);
}

// ---------------------------------------------------------------- output
const settingsPaths = new Set(settings.map((s) => s.path));
const problems = [
  ...menu.filter((m) => !routeFor(m.path) || routeFor(m.path) === "*").map((m) => ({ what: `menu "${m.label}" -> ${m.path}`, why: "no route" })),
  ...Object.entries(legacy).filter(([, v]) => !settingsPaths.has(`/settings/${v}`)).map(([k, v]) => ({ what: `LEGACY ${k} -> ${v}`, why: "no such Settings page" })),
  ...links.filter((l) => l.route === "*" && !(l.target.startsWith("/settings/") && settingsPaths.has(l.target.split(/[?#]/)[0])))
    .filter((l) => !/^\/(api|static|media|uploads)\//.test(l.target))
    .map((l) => ({ what: `${l.file}:${l.line} "${l.label}" -> ${l.target}`, why: "no route (falls to Not found)" })),
  ...links.filter((l) => l.target === "/settings" && l.label && !/^(all )?settings$/i.test(l.label) && !/settings[\/]/i.test(l.file))
    .map((l) => ({ what: `${l.file}:${l.line} "${l.label}" -> /settings`, why: "opens the Settings home, not the page that does it" })),
];
const out = { generated: new Date().toISOString().slice(0, 10), routes, menu, settings, legacy, links, problems, tours: [...tours].sort(),
  i18nKeys: Object.keys(EN).filter((k) => k.includes(".")).sort() };
fs.writeFileSync(path.join(WEB, "e2e", "route-map.json"), JSON.stringify(out, null, 1));

const esc = (s) => String(s ?? "").replace(/\|/g, "\\|");
const md = [];
md.push("# Part 34 - route map (label -> expected page)", "");
md.push(`Generated by \`node e2e/tools/route-map.mjs\` (frontend/) on ${out.generated} from the code - do not edit by hand.`);
md.push("The click crawler (frontend/e2e) uses e2e/route-map.json: a click whose label is listed here must land on the listed page;");
md.push("for Settings pages the page's h2 must read the listed heading. Anything else is reported as a WRONG REDIRECT.", "");
md.push(`Totals: ${routes.length} routes, ${menu.length} menu entries, ${settings.length} Settings pages, ${Object.keys(legacy).length} Settings short names, ${links.length} links/buttons in code, **${problems.length} problems**.`, "");
md.push("## Problems found by the map", "");
md.push(problems.length ? "| What | Why |\n|---|---|\n" + problems.map((p) => `| ${esc(p.what)} | ${p.why} |`).join("\n") : "None.");
md.push("", "## Menu", "", "| Area | Label | Path | Permission | Route |", "|---|---|---|---|---|");
for (const m of menu) md.push(`| ${m.area} | ${esc(m.label)} | ${m.path} | ${esc(m.permission)} | ${routeFor(m.path) ?? "-"} |`);
md.push("", "## Settings catalog (/settings/<category>/<page>)", "", "| Category | Page (heading) | Path | Who | Module |", "|---|---|---|---|---|");
for (const s of settings) md.push(`| ${esc(s.category)} | ${esc(s.heading)} | ${s.path} | ${esc(s.visible)}${s.advanced ? " (advanced)" : ""} | ${s.module} |`);
md.push("", "## Settings short names (catalog.tsx LEGACY: `go(\"x\")` / old links)", "", "| Short name | Opens |", "|---|---|");
for (const [k, v] of Object.entries(legacy)) md.push(`| ${k} | /settings/${v} |`);
md.push("", "## Router", "", "| Path | Element |", "|---|---|");
for (const r of routes) md.push(`| ${r.path} | \`${esc(r.element)}\` |`);
md.push("", "## Buttons and links in the code", "", "| File:line | Label | Kind | Goes to | Route |", "|---|---|---|---|---|");
for (const l of links) md.push(`| ${l.file}:${l.line} | ${esc(l.label) || "-"} | ${l.kind} | ${esc(l.target)} | ${l.route ?? "-"} |`);
fs.mkdirSync(path.join(ROOT, "docs", "ui"), { recursive: true });
fs.writeFileSync(path.join(ROOT, "docs", "ui", "PART34_ROUTE_MAP.md"), md.join("\n") + "\n");
console.log(`route map: ${routes.length} routes, ${menu.length} menu, ${settings.length} settings pages, ${links.length} links, ${problems.length} problems`);
for (const p of problems) console.log("  PROBLEM", p.what, "-", p.why);
