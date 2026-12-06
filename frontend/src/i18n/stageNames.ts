// Part 35: hiring pipeline stages. The default pipeline is seeded with English names made from the stage code
// ("bgv_cleared" -> "Bgv Cleared"); while a company keeps that name the screen shows the product's own word for the
// stage in the person's language. A name the company typed itself is data and is shown as written.
import { currentLocale, tOr } from ".";

const seeded = (code: string) => code.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());

export function stageLabel(stage: { code: string; name_i18n?: Record<string, string> | null }): string {
  const names = stage.name_i18n ?? {};
  const own = names[currentLocale()];
  if (own && currentLocale() !== "en") return own;
  const en = names.en || "";
  if (!en || en.toLowerCase() === seeded(stage.code).toLowerCase()) return tOr(`status.${stage.code}`, en || seeded(stage.code));
  return en;
}

/** The seeded "Default Hiring Pipeline" in the person's language; a template the company named stays as written. */
export function pipelineLabel(name: string): string {
  return name === "Default Hiring Pipeline" ? tOr("pipeline.default_name", name) : name;
}
