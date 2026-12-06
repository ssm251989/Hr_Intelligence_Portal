// Part 35: lists English words written straight into screens (JSX text and label / placeholder / title / helperText /
// aria-label strings that do not go through t()). A static helper for the Hindi / Tamil sweep, not a test.
//   node scripts/find-english.mjs [path-substring]   -> file:line  text
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, relative, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "src");
const only = process.argv[2];
const walk = (d, out = []) => {
  for (const n of readdirSync(d)) {
    const p = join(d, n);
    if (statSync(p).isDirectory()) { if (n !== "i18n") walk(p, out); }
    else if (/\.tsx$/.test(n) && !/\.test\.tsx$/.test(n)) out.push(p);
  }
  return out;
};
const WORDS = /[A-Za-z]{2,}(?:\s+[A-Za-z][A-Za-z'.,!?-]*)*/;
const hits = [];
for (const f of walk(ROOT)) {
  const rel = relative(ROOT, f).replace(/\\/g, "/");
  if (only && !rel.includes(only)) continue;
  const lines = readFileSync(f, "utf8").split("\n");
  lines.forEach((line, i) => {
    if (/^\s*(\/\/|\*|\/\*)/.test(line) || /console\.|import |className=|data-testid/.test(line)) return;
    // JSX text between tags: >Some words<
    for (const m of line.matchAll(/>\s*([^<>{}`]*[A-Za-z]{3,}[^<>{}`]*)\s*</g)) {
      const txt = m[1].trim();
      if (txt && WORDS.test(txt) && !/^[A-Z0-9_]+$/.test(txt) && !/=>|&&|\|\||\(\)/.test(txt)) hits.push(`${rel}:${i + 1}  ${txt}`);
    }
    // string props
    for (const m of line.matchAll(/\b(label|placeholder|title|helperText|aria-label|tooltip|emptyText|alt)=["']([^"']*[A-Za-z]{3,}[^"']*)["']/g)) hits.push(`${rel}:${i + 1}  ${m[1]}="${m[2]}"`);
    // fallback strings: extractErrorMessage(err, "English")
    for (const m of line.matchAll(/extractErrorMessage\([^,]+,\s*"([^"]*[A-Za-z]{3,}[^"]*)"/g)) hits.push(`${rel}:${i + 1}  error="${m[1]}"`);
  });
}
console.log(hits.join("\n"));
console.error(`${hits.length} places`);
