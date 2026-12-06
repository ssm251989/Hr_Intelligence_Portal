import type { CandidateApplicationRow } from "../api/types";
import { t as globalT, type TFunction } from "../i18n";

// Part 17.4: the ONE score shown everywhere -- the "Match score" (0-100) = composite_score.
// match_score (the AI resume-fit) is only a factor inside it ("Skills match (AI)") and is
// used here as a fallback only for applications scored before composite_score existed; the
// tooltip says so. Every list, card, chart and export uses this one definition.
export function matchScoreDisplay(
  row: Pick<CandidateApplicationRow, "composite_score" | "match_score">,
  t: TFunction = globalT,
): { value: number | null; tooltip: string } {
  if (row.composite_score != null) {
    return {
      value: row.composite_score,
      tooltip:
        row.match_score != null
          ? t("screening.score.tip", { ai: Math.round(row.match_score) })
          : t("screening.score.tip_no_ai"),
    };
  }
  if (row.match_score != null) {
    return { value: row.match_score, tooltip: t("screening.score.tip_legacy") };
  }
  return { value: null, tooltip: "" };
}

// Part 35: the server writes the screening Remarks in English (backend app/screening/service.py
// describe_screening_audit_entry: "Above shortlist threshold (Match score 82)", "Knocked out", "Strong fit (score 7)" ...).
// Known shapes are shown in the user's language; anything else (e.g. typed interview remarks) shows as sent.
const REMARK_HEADS: Record<string, string> = {
  "Above shortlist threshold": "screeningRemarks.above",
  "Below shortlist threshold": "screeningRemarks.below",
  "Knocked out": "screeningRemarks.knocked_out",
  Screened: "screeningRemarks.screened",
  "Strong fit": "screeningRemarks.strong_fit",
  "Possible fit": "screeningRemarks.possible_fit",
  "Weak fit": "screeningRemarks.weak_fit",
};
export function screeningRemarksText(text: string | null | undefined, t: TFunction = globalT): string {
  if (!text) return text ?? "";
  const failed = /^AI screening failed: (.*)$/s.exec(text);
  if (failed) return t("screeningRemarks.failed", { error: failed[1] === "unknown error" ? t("screeningRemarks.unknown_error") : failed[1] });
  const [main, ...tails] = text.trim().split(" -- ");
  const m = /^(.+?)(?: \((Match score|score) ([\d.]+)(?:\/100)?\))?$/.exec(main);
  const key = m ? REMARK_HEADS[m[1]] : undefined;
  if (!m || !key) return text;
  const head = t(key);
  let out = m[3] ? t("screeningRemarks.with_score", { text: head, score: m[3] }) : head;
  // the "-- knocked out: ..." / "-- missing required: ...; missing preferred: ..." tail; the skills and reasons are data
  for (const tail of tails) {
    const parts = tail.split("; ").map((p) => {
      const g = /^(knocked out|missing required|missing preferred|missing|Soft skills to verify in interview)(?:: | )?(.*)$/s.exec(p);
      if (!g) return p;
      const k = REMARK_TAILS[g[1]];
      return g[2] ? t(`${k}_list`, { list: g[2] }) : t(k);
    });
    out += ` -- ${parts.join("; ")}`;
  }
  return out;
}
const REMARK_TAILS: Record<string, string> = {
  "knocked out": "screeningRemarks.tail.knocked_out", "missing required": "screeningRemarks.tail.missing_required",
  "missing preferred": "screeningRemarks.tail.missing_preferred", missing: "screeningRemarks.tail.missing",
  "Soft skills to verify in interview": "screeningRemarks.tail.soft",
};

/** @deprecated Kept so older callers keep working; same as matchScoreDisplay. */
export const screeningScoreDisplay = matchScoreDisplay;
