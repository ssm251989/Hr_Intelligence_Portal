// Part 35: text the server writes (health checks, setup steps) in the person's language. The server sends its
// English plus a key and values; the screen shows the bundle text for that key (i18n/pages/serverText.ts) and falls
// back to the English when there is none, so a new server message never shows a made-up name.
import { tOr, type Vars } from ".";
import { formatDate } from "../utils/datetime";

type RawVars = Record<string, unknown> | null | undefined;

function prepare(vars: RawVars): Vars {
  const out: Vars = {};
  for (const [k, v] of Object.entries(vars ?? {})) {
    if (Array.isArray(v)) out[k] = v.map((id) => tOr(`syshealth.job.${id}`, String(id))).join(", ");
    else if (k === "date" && typeof v === "string") out[k] = formatDate(v, { year: "always" });
    else if (typeof v === "number" || typeof v === "string") out[k] = v;
    else out[k] = String(v ?? "");
  }
  return out;
}

/** `base` + optional `part` ("message" / "fix" / "action"); a missing "a.b.c.part" tries "a.b.part" so shared lines
 *  (one "fix" for every unconnected service) are written once. */
export function serverText(base: string | null | undefined, part: string | null, english: string, vars?: RawVars): string {
  if (!base) return english;
  const v = prepare(vars);
  const key = part ? `${base}.${part}` : base;
  const direct = tOr(key, "", v);
  if (direct) return direct;
  if (part && base.includes(".")) {
    const parent = `${base.slice(0, base.lastIndexOf("."))}.${part}`;
    const shared = tOr(parent, "", v);
    if (shared) return shared;
  }
  return english;
}

/** Health issue / system-health item / setup step, as the API sends them. */
export interface ServerWords {
  i18n?: string | null;
  vars?: Record<string, unknown> | null;
}

export const issueText = (i: ServerWords & { message: string; fix?: string; action_label?: string }, part: "message" | "fix" | "action") =>
  serverText(i.i18n, part, (part === "message" ? i.message : part === "fix" ? i.fix : i.action_label) ?? "", i.vars);

/** Part 35: an audit-log action code ("offer_sent") in plain words in the person's language (i18n/pages/auditActions.ts,
 *  automation.ts); a code with no line yet is shown with its underscores turned into spaces. */
export function auditActionLabel(code: string | null | undefined): string {
  if (!code) return "—";
  const plain = code.replace(/[_.]+/g, " ").trim();
  return tOr(`autom.audit.action.${code}`, plain.charAt(0).toUpperCase() + plain.slice(1));
}

// Part 35: the to-do subtitles the server writes in English (backend app/experience/inbox.py) and the record types it
// sends as codes ("job_role") are shown in the user's language; anything else (names, departments) stays as sent.
const TODO_SUBTITLE_KEYS: Record<string, string> = {
  "approve to create the employee": "homeWidgets.sub.create_employee",
  "IT: mailbox": "homeWidgets.sub.it_mailbox",
  "interviewer can't make it": "homeWidgets.sub.interviewer_declined",
  "new time asked": "homeWidgets.sub.new_time",
  interviewers: "homeWidgets.sub.interviewers",
  "pick another interviewer for each": "homeWidgets.sub.reassign",
  "pick the interview result": "homeWidgets.sub.interview_result",
  "check the JD, then publish": "homeWidgets.sub.check_jd",
  "your team - then HR confirms the last day": "homeWidgets.sub.resignation",
  "performance review": "homeWidgets.sub.performance_review",
  "not linked yet": "homeWidgets.sub.not_linked",
};
export function todoSubtitle(sub: string): string {
  const key = TODO_SUBTITLE_KEYS[sub] ?? (/^[a-z_]+$/.test(sub) ? `homeWidgets.entity.${sub}` : undefined);
  return tOr(key, sub.replace(/_/g, " "));
}

/** Part 35: a hiring activity line ("Job created: <title>") in the person's language, built from the audit action and the
 *  names the server sends (data, shown as written). Old servers without `action` keep their English message. */
export function activityText(item: { message: string; action?: string | null; entity_type?: string | null; subject?: Record<string, unknown> | null }): string {
  if (!item.action || !item.subject) return item.message;
  const s = item.subject;
  const text = (v: unknown, fallbackKey: string) => (typeof v === "string" && v ? v : tOr(fallbackKey, ""));
  if (item.entity_type === "job_role") {
    const title = text(s.title, "activity.a_job");
    const special: Record<string, string> = {
      job_role_created: "activity.job.created", job_reopened: "activity.job.reopened",
      job_auto_closed_deadline_passed: "activity.job.closed_deadline", job_auto_closed_positions_filled: "activity.job.closed_filled",
      job_platforms_published: s.status === "published" ? "activity.job.published" : "activity.job.unpublished",
    };
    return serverText(special[item.action] ?? "activity.other_job", null, item.message, { title, what: auditActionLabel(item.action) });
  }
  const vars = { candidate: text(s.candidate, "activity.a_candidate"), job: text(s.job, "activity.a_job"), what: auditActionLabel(item.action) };
  const special: Record<string, string> = { application_created: "activity.app.created", onboarding_completed: "activity.app.hired" };
  return serverText(special[item.action] ?? "activity.other_app", null, item.message, vars);
}

/** Part 35: the i-th shortlisting insight in the person's language (falls back to the server's English sentence). */
export function insightText(english: string, keyed: { key: string; vars?: Record<string, unknown> } | undefined): string {
  return keyed ? serverText(keyed.key, null, english, keyed.vars) : english;
}
