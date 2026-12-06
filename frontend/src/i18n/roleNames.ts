import { tOr } from ".";

/** Part 35: "Hiring Manager" -> "हायरिंग मैनेजर"; "hiring_manager" (a login's role code) too. A company's own role keeps its name. */
export function roleLabel(name: string | null | undefined): string {
  if (!name) return "";
  const slug = name.toLowerCase().replace(/&/g, " ").replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
  return tOr(`roleName.${slug}`, name);
}
