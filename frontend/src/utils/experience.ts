import { t } from "../i18n";

// Shared by every place a job's experience_min_years/experience_max_years is displayed
// (Jobs List CSV export, Job Details dialog, Careers list/detail pages) -- one formatter
// so "3-5 yrs" / "5+ yrs" never gets rendered slightly differently in two places.
// Part 35: in the person's language ("2-7 वर्ष" / "2-7 ஆண்டுகள்").
export function formatExperienceRange(
  minYears?: number | null,
  maxYears?: number | null,
): string | null {
  if (minYears == null && maxYears == null) return null;
  if (maxYears == null) return t("experience.from", { min: String(minYears) });
  if (minYears == null) return t("experience.up_to", { max: String(maxYears) });
  if (minYears === maxYears) return t("experience.exact", { min: String(minYears) });
  return t("experience.range", { min: String(minYears), max: String(maxYears) });
}
