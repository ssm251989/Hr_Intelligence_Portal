import { useCallback, useEffect, useState } from "react";
import { Link as RouterLink, useSearchParams } from "react-router-dom";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Card from "@mui/material/Card";
import Chip from "@mui/material/Chip";
import Dialog from "@mui/material/Dialog";
import DialogContent from "@mui/material/DialogContent";
import DialogTitle from "@mui/material/DialogTitle";
import Grid from "@mui/material/Grid";
import MenuItem from "@mui/material/MenuItem";
import Stack from "@mui/material/Stack";
import Switch from "@mui/material/Switch";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";
import { useTheme } from "@mui/material/styles";

import { http } from "../../api/client";
import { tOr, useT } from "../../i18n";
import { serverText } from "../../i18n/serverText";
import { PageHeader, StatTile } from "../../ui-kit";
import EmptyState from "../../ui-kit/EmptyState";
import { formatDateTime } from "../../utils/datetime";

// Part 26: HR Autopilot -- automatic agents that work without anyone asking. Shows what they did
// (with the company rule that allowed each decision), their switches and decision rules, and Run now.
// Part 29: the HR agents console -- "Waiting for you" (the decisions the agents prepared: approve, change
// and approve, decline), "Ask the agents" (opens the HR assistant team) and each candidate's journey.

type Outcome = "done" | "decided" | "proposed" | "escalated" | "skipped" | "failed";
interface AgentRow { key: string; enabled: boolean; last_7_days: Partial<Record<Outcome, number>> }
interface Overview {
  enabled: boolean; agents: AgentRow[]; rules: Record<string, number | boolean>; options: Record<string, number | boolean>;
  jobs: Record<string, { last_run?: string; ok?: boolean }>; can_configure: boolean;
}
interface Waiting {
  id: string; kind: string; title: string; by_agent?: string | null; entity_type?: string | null; entity_id?: string | null;
  created_at?: string | null; payload: Record<string, unknown>;
}
interface Item {
  id: string; agent: string; trigger: string; event?: string | null; action: string; outcome: Outcome; rule?: string | null;
  summary: string; at?: string | null; link?: string | null;
  // Part 35: details.i18n = the summary's key + values (i18n/pages/autopilotSummaries.ts); older rows have none
  details?: { text?: string; i18n?: { key?: string; vars?: Record<string, unknown> } | null };
  entity_type?: string | null; entity_id?: string | null;
}

const KPI_EMOJI = { done: "check", decided: "magic", proposed: "inbox", escalated: "bell" } as const;

const OUTCOME_COLOR: Record<Outcome, "default" | "success" | "warning" | "info" | "error" | "primary"> = {
  done: "success", decided: "primary", proposed: "info", escalated: "warning", skipped: "default", failed: "error",
};
const NUMBER_RULES = ["shortlist_min_score", "salary_max_over_band_pct", "joining_dates_after_days"];
const RUNNABLE = ["watchdog", "sourcing", "onboarding", "exit", "briefing"];

// Part 35: the activity line in the person's language. A value sent as a code (`why` + `why_code`, `where_codes`) is
// worded here first; the server's English for it stays the fallback, as does the whole English summary.
const CODE_WORDS: Record<string, string> = { blocking: "autopilot.missing", notset: "autopilot.missing" };
function summaryOf(it: Item): string {
  const i18n = it.details?.i18n;
  if (!i18n?.key) return it.summary;
  const raw = i18n.vars ?? {};
  const plain: Record<string, string | number> = {};
  for (const [k, v] of Object.entries(raw)) if (typeof v === "string" || typeof v === "number") plain[k] = v;
  const vars: Record<string, unknown> = { ...plain };
  for (const [k, v] of Object.entries(raw)) {
    const m = /^(\w+)_codes?$/.exec(k);
    if (!m) continue;
    const name = m[1];
    const word = (code: unknown) => tOr(`${CODE_WORDS[name] ?? `autopilot.sumpart.${name}`}.${String(code)}`, "", plain);
    if (Array.isArray(v)) {
      const words = v.map(word);
      if (words.every(Boolean)) vars[name] = words.join(", ");
    } else if (v) {
      vars[name] = word(v) || plain[name] || "";
    }
    delete vars[k];
  }
  return serverText(i18n.key, null, it.summary, vars);
}

const agentOf = (byAgent?: string | null) => (byAgent ?? "").replace("autopilot.", "");
const openPath = (w: Waiting) =>
  w.entity_type === "application" && w.entity_id ? `/candidates/${w.entity_id}` : w.entity_type === "separation" ? "/exits"
    : w.entity_type === "preboarding_case" ? "/onboarding" : w.entity_type === "job_role" ? "/jobs" : null;
// Part 30.1: the Job agent's "Publish <job>" card lists what the job still needs
type Missing = { field: string; blocking?: boolean };
// Part 30.3: the Scheduling agent's "Interview result" card
const RESULTS = ["move_forward", "reject", "another_round"] as const;
type Summary = { strengths?: string[]; concerns?: string[]; disagreements?: string[]; why?: string } | null;
const missingOf = (w: Waiting, blocking = true) =>
  ((w.payload.missing ?? []) as Missing[]).filter((m) => (m.blocking !== false) === blocking).map((m) => m.field);

export default function AutopilotPage() {
  const t = useT();
  const f = useTheme().palette.fresh;
  const [params] = useSearchParams();
  const [ov, setOv] = useState<Overview | null>(null);
  const [items, setItems] = useState<Item[]>([]);
  const [agent, setAgent] = useState("");
  const [outcome, setOutcome] = useState("");
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [open, setOpen] = useState<Item | null>(null);
  const [waiting, setWaiting] = useState<Waiting[]>([]);
  const [editing, setEditing] = useState<Waiting | null>(null);
  const [edits, setEdits] = useState<Record<string, string>>({});
  const [journey, setJourney] = useState<Item[] | null>(null);
  const [journeyOf, setJourneyOf] = useState<"application" | "job">("application");

  const load = useCallback(() => {
    http.get<Overview>("/api/v1/ui/autopilot/overview").then(setOv).catch(() => setOv(null));
    const q = new URLSearchParams({ limit: "100", ...(agent ? { agent } : {}), ...(outcome ? { outcome } : {}) });
    http.get<{ items: Item[] }>(`/api/v1/ui/autopilot/activity?${q}`).then((r) => setItems(r.items)).catch(() => setItems([]));
    http.get<{ items: Waiting[] }>("/api/v1/ui/autopilot/waiting").then((r) => setWaiting(r.items)).catch(() => setWaiting([]));
  }, [agent, outcome]);
  useEffect(load, [load]);

  // a briefing link from the bell: /autopilot?briefing=<id>
  useEffect(() => {
    const id = params.get("briefing");
    if (id) http.get<Item>(`/api/v1/ui/autopilot/activity/${id}`).then(setOpen).catch(() => undefined);
  }, [params]);

  const save = async (key: string, value: unknown) => {
    try {
      await http.put(`/api/v1/ui/autopilot/settings/${key}`, { value });
      setMsg({ ok: true, text: t("autopilot.saved") });
      load();
    } catch (e) {
      setMsg({ ok: false, text: (e as Error).message || t("autopilot.error") });
    }
  };
  const runNow = async (what: string) => {
    try {
      await http.post(`/api/v1/ui/autopilot/run/${what}`, {});
      setMsg({ ok: true, text: t("autopilot.ran", { agent: t(`autopilot.agent.${what}`) }) });
      load();
    } catch (e) {
      setMsg({ ok: false, text: (e as Error).message || t("autopilot.error") });
    }
  };

  const decide = async (w: Waiting, action: "approve" | "edit" | "reject", edited?: Record<string, unknown>) => {
    try {
      await http.post(`/api/v1/intelligence/agents/suggestions/${w.id}/decision`, { action, edited_payload: edited });
      setMsg({ ok: true, text: t(action === "reject" ? "autopilot.declined" : "autopilot.approved") });
      setEditing(null);
      window.dispatchEvent(new Event("approvals-changed"));
      load();
    } catch (e) {
      setMsg({ ok: false, text: (e as Error).message || t("autopilot.error") });
    }
  };
  const startEdit = (w: Waiting) => {
    setEditing(w);
    setEdits({ last_working_day: String(w.payload.last_working_day ?? ""), waived_days: String(w.payload.waived_days ?? 0),
      jd_text: String(w.payload.jd_text ?? ""), decision: String(w.payload.decision ?? ""), reason: String(w.payload.reason ?? "") });
  };
  const showJourney = (entityType: string, id: string) => {
    const job = entityType === "job_role";
    setJourneyOf(job ? "job" : "application");
    http.get<{ items: Item[] }>(`/api/v1/ui/autopilot/journey/${job ? "job/" : ""}${id}`).then((r) => setJourney(r.items)).catch(() => setJourney([]));
  };

  const total = (o: Outcome) => (ov?.agents ?? []).reduce((s, a) => s + (a.last_7_days[o] ?? 0), 0);
  const can = !!ov?.can_configure;

  return (
    <Box>
      <PageHeader emoji="robot" title={t("autopilot.title")} purpose={t("autopilot.purpose")}
        primary={ov && can ? (
          <Stack direction="row" spacing={1} alignItems="center">
            <Typography sx={{ fontWeight: 600 }}>{t(ov.enabled ? "autopilot.on" : "autopilot.off")}</Typography>
            <Switch checked={ov.enabled} onChange={(e) => save("autopilot.enabled", e.target.checked)} inputProps={{ "aria-label": t("autopilot.master") }} />
          </Stack>
        ) : undefined} />
      {msg && <Alert severity={msg.ok ? "success" : "error"} onClose={() => setMsg(null)} sx={{ mb: 2 }}>{msg.text}</Alert>}
      {ov && !ov.enabled && <Alert severity="info" sx={{ mb: 2 }}>{t("autopilot.is_off")}</Alert>}

      <Card sx={{ p: 2, mb: 2 }}>
        <Stack direction={{ xs: "column", sm: "row" }} spacing={1} alignItems={{ sm: "center" }} sx={{ mb: 1 }}>
          <Box sx={{ flex: 1 }}>
            <Typography variant="h6">{t("autopilot.waiting")}{waiting.length ? ` (${waiting.length})` : ""}</Typography>
            <Typography variant="body2" sx={{ color: f.muted }}>{t("autopilot.waiting_help")}</Typography>
          </Box>
          <Button variant="outlined" onClick={() => window.dispatchEvent(new Event("open-hr-assistant"))}>{t("autopilot.ask")}</Button>
        </Stack>
        {waiting.length === 0 ? (
          <Typography variant="body2" sx={{ color: f.muted, py: 1 }}>{t("autopilot.waiting_empty")}</Typography>
        ) : waiting.map((w) => {
          const path = openPath(w);
          const note = (w.payload.note ?? w.payload.reason) as string | undefined;
          return (
            <Stack key={w.id} direction={{ xs: "column", sm: "row" }} spacing={1} alignItems={{ sm: "center" }} sx={{ py: 1, borderTop: `1px solid ${f.line}` }}>
              <Box sx={{ flex: 1, minWidth: 0 }}>
                <Typography sx={{ fontWeight: 600 }}>{w.title.replace(/ \(Autopilot: [a-z_]+\)$/, "")}</Typography>
                <Typography variant="caption" sx={{ color: f.muted }}>
                  {w.by_agent ? t("autopilot.by_agent", { agent: t(`autopilot.agent.${agentOf(w.by_agent)}`) }) : ""}
                  {w.created_at ? ` · ${formatDateTime(w.created_at)}` : ""}
                </Typography>
                {note && <Typography variant="body2" sx={{ color: f.muted }}>{note}</Typography>}
                {missingOf(w).length > 0 && (
                  <Typography variant="body2" color="warning.main">
                    {t("autopilot.fill_before", { fields: missingOf(w).map((m) => t(`autopilot.missing.${m}`)).join(", ") })}
                  </Typography>
                )}
                {w.kind === "agent_interview_outcome" && (() => {
                  const s = w.payload.summary as Summary;
                  const lines = [...(s?.concerns ?? []).map((c) => `– ${c}`), ...(s?.disagreements ?? []).map((d) => `≠ ${d}`)].slice(0, 3);
                  return (
                    <>
                      {lines.map((l) => <Typography key={l} variant="body2" sx={{ color: f.muted }}>{l}</Typography>)}
                      <Typography variant="body2" sx={{ fontWeight: 600 }}>
                        {w.payload.majority ? t("autopilot.result.majority", { result: t(`autopilot.result.${w.payload.majority}`) }) : t("autopilot.result.tie")}
                      </Typography>
                    </>
                  );
                })()}
                {missingOf(w, false).length > 0 && (
                  <Typography variant="body2" sx={{ color: f.muted }}>
                    {t("autopilot.not_set", { fields: missingOf(w, false).map((m) => t(`autopilot.missing.${m}`)).join(", ") })}
                  </Typography>
                )}
              </Box>
              <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap">
                {path && <Button size="small" component={RouterLink} to={path}>{t("autopilot.open")}</Button>}
                {(w.kind === "agent_resignation_approve" || w.kind === "agent_job_publish" || w.kind === "agent_interview_outcome") && <Button size="small" variant="outlined" onClick={() => startEdit(w)}>{t("autopilot.edit_approve")}</Button>}
                <Button size="small" variant="contained" color="success" disabled={w.kind === "agent_interview_outcome" && !w.payload.decision}
                  onClick={() => decide(w, "approve")}>{t("autopilot.approve")}</Button>
                <Button size="small" variant="outlined" color="error" onClick={() => decide(w, "reject")}>{t("autopilot.decline")}</Button>
              </Stack>
            </Stack>
          );
        })}
      </Card>

      <Grid container spacing={2} sx={{ mb: 2 }}>
        {(["done", "decided", "proposed", "escalated"] as const).map((o) => (
          <Grid key={o} size={{ xs: 6, md: 3 }}><StatTile emoji={KPI_EMOJI[o]} value={total(o)} label={t(`autopilot.kpi.${o}`)} /></Grid>
        ))}
      </Grid>

      <Grid container spacing={2}>
        <Grid size={{ xs: 12, md: 5 }}>
          <Card sx={{ p: 2, mb: 2 }}>
            <Typography variant="h6" sx={{ mb: 1 }}>{t("autopilot.agents")}</Typography>
            {(ov?.agents ?? []).map((a) => (
              <Stack key={a.key} direction="row" alignItems="center" spacing={1} sx={{ py: 0.75, borderBottom: `1px solid ${f.line}` }}>
                <Box sx={{ flex: 1, minWidth: 0 }}>
                  <Typography sx={{ fontWeight: 600 }}>{t(`autopilot.agent.${a.key}`)}</Typography>
                  <Typography variant="body2" sx={{ color: f.muted }}>{t(`autopilot.agent_help.${a.key}`)}</Typography>
                </Box>
                {can && RUNNABLE.includes(a.key) && <Button size="small" disabled={!ov?.enabled} onClick={() => runNow(a.key)}>{t("autopilot.run_now")}</Button>}
                <Switch size="small" checked={a.enabled} disabled={!can} onChange={(e) => save(`autopilot.${a.key}.enabled`, e.target.checked)}
                  inputProps={{ "aria-label": t(`autopilot.agent.${a.key}`) }} />
              </Stack>
            ))}
          </Card>
          <Card sx={{ p: 2 }}>
            <Typography variant="h6">{t("autopilot.rules")}</Typography>
            <Typography variant="body2" sx={{ color: f.muted, mb: 1 }}>{t("autopilot.rules_help")}</Typography>
            {ov && Object.entries(ov.rules).map(([key, value]) => (
              <Stack key={key} direction="row" alignItems="center" spacing={1} sx={{ py: 0.75 }}>
                <Typography variant="body2" sx={{ flex: 1 }}>{t(`autopilot.rule.${key}`)}</Typography>
                {NUMBER_RULES.includes(key) ? (
                  <TextField size="small" type="number" defaultValue={Number(value) || 0} disabled={!can} sx={{ width: 90 }}
                    onBlur={(e) => Number(e.target.value) !== Number(value) && save(`autopilot.rules.${key}`, Number(e.target.value))}
                    inputProps={{ min: 0, "aria-label": t(`autopilot.rule.${key}`) }} />
                ) : (
                  <Switch size="small" checked={!!value} disabled={!can} onChange={(e) => save(`autopilot.rules.${key}`, e.target.checked)}
                    inputProps={{ "aria-label": t(`autopilot.rule.${key}`) }} />
                )}
              </Stack>
            ))}
          </Card>
        </Grid>

        <Grid size={{ xs: 12, md: 7 }}>
          <Card sx={{ p: 2 }}>
            <Stack direction={{ xs: "column", sm: "row" }} spacing={1} alignItems={{ sm: "center" }} sx={{ mb: 1 }}>
              <Typography variant="h6" sx={{ flex: 1 }}>{t("autopilot.activity")}</Typography>
              <TextField select size="small" label={t("autopilot.filter_agent")} value={agent} onChange={(e) => setAgent(e.target.value)} sx={{ minWidth: 150 }}>
                <MenuItem value="">{t("autopilot.all")}</MenuItem>
                {(ov?.agents ?? []).map((a) => <MenuItem key={a.key} value={a.key}>{t(`autopilot.agent.${a.key}`)}</MenuItem>)}
              </TextField>
              <TextField select size="small" label={t("autopilot.filter_outcome")} value={outcome} onChange={(e) => setOutcome(e.target.value)} sx={{ minWidth: 150 }}>
                <MenuItem value="">{t("autopilot.all")}</MenuItem>
                {(Object.keys(OUTCOME_COLOR) as Outcome[]).map((o) => <MenuItem key={o} value={o}>{t(`autopilot.outcome.${o}`)}</MenuItem>)}
              </TextField>
            </Stack>
            {items.length === 0 ? (
              <EmptyState compact title={t("autopilot.empty")} hint={t("autopilot.empty_hint")} />
            ) : items.map((it) => (
              <Stack key={it.id} direction="row" spacing={1.5} sx={{ py: 1, borderBottom: `1px solid ${f.line}` }}>
                <Box sx={{ minWidth: 0, flex: 1 }}>
                  <Stack direction="row" spacing={0.75} alignItems="center" sx={{ mb: 0.25, flexWrap: "wrap" }}>
                    <Chip size="small" color={OUTCOME_COLOR[it.outcome]} label={t(`autopilot.outcome.${it.outcome}`)} />
                    <Typography variant="caption" sx={{ color: f.muted }}>
                      {t(`autopilot.agent.${it.agent}`)} · {t(`autopilot.trigger.${it.trigger}`)} · {it.at ? formatDateTime(it.at) : ""}
                    </Typography>
                  </Stack>
                  <Typography variant="body2">{summaryOf(it)}</Typography>
                  {it.rule && <Typography variant="caption" sx={{ color: f.muted }}>{t("autopilot.by_rule", { rule: t(`autopilot.rule.${it.rule.replace("autopilot.rules.", "")}`) })}</Typography>}
                </Box>
                <Stack spacing={0.5} alignItems="flex-end">
                  {it.agent === "briefing" && <Button size="small" onClick={() => http.get<Item>(`/api/v1/ui/autopilot/activity/${it.id}`).then(setOpen)}>{t("autopilot.read")}</Button>}
                  {(it.entity_type === "application" || it.entity_type === "job_role") && it.entity_id && (
                    <Button size="small" onClick={() => showJourney(it.entity_type as string, it.entity_id as string)}>{t("autopilot.journey")}</Button>
                  )}
                  {it.link && <Button size="small" component={RouterLink} to={it.link}>{t("autopilot.open")}</Button>}
                </Stack>
              </Stack>
            ))}
          </Card>
        </Grid>
      </Grid>

      <Dialog open={!!open} onClose={() => setOpen(null)} maxWidth="sm" fullWidth>
        <DialogTitle>{t("autopilot.briefing_title")}</DialogTitle>
        <DialogContent><Typography sx={{ whiteSpace: "pre-wrap" }}>{open?.details?.text ?? (open ? summaryOf(open) : "")}</Typography></DialogContent>
      </Dialog>

      <Dialog open={!!editing} onClose={() => setEditing(null)} maxWidth={editing?.kind === "agent_job_publish" ? "md" : editing?.kind === "agent_interview_outcome" ? "sm" : "xs"} fullWidth>
        <DialogTitle>{editing?.title.replace(/ \(Autopilot: [a-z_]+\)$/, "")}</DialogTitle>
        <DialogContent>
          {editing?.kind === "agent_interview_outcome" ? (
          <Stack spacing={2} sx={{ pt: 1 }}>
            {((editing.payload.scorecards ?? []) as { interviewer: string; overall: number | null; recommendation: string | null; comments: string }[]).map((c) => (
              <Box key={c.interviewer}>
                <Typography variant="body2" sx={{ fontWeight: 600 }}>
                  {c.interviewer} · {c.overall ?? "–"}/5{c.recommendation ? ` · ${t(`autopilot.result.${c.recommendation === "selected" ? "move_forward" : c.recommendation === "rejected" ? "reject" : "another_round"}`)}` : ""}
                </Typography>
                {c.comments && <Typography variant="body2" sx={{ color: f.muted, whiteSpace: "pre-wrap" }}>{c.comments}</Typography>}
              </Box>
            ))}
            <TextField select label={t("autopilot.result.pick")} value={edits.decision ?? ""} onChange={(e) => setEdits({ ...edits, decision: e.target.value })}>
              {RESULTS.map((r) => <MenuItem key={r} value={r}>{t(`autopilot.result.${r}`)}</MenuItem>)}
            </TextField>
            <TextField multiline minRows={2} label={t("autopilot.result.reason")} value={edits.reason ?? ""} onChange={(e) => setEdits({ ...edits, reason: e.target.value })}
              helperText={edits.decision === "reject" ? t("autopilot.result.reason_needed") : undefined} />
            <Button variant="contained" color="success" disabled={!edits.decision || (edits.decision === "reject" && !(edits.reason ?? "").trim())}
              onClick={() => decide(editing, "edit", { ...editing.payload, decision: edits.decision, reason: edits.reason ?? "" })}>
              {t("autopilot.approve")}
            </Button>
          </Stack>
          ) : editing?.kind === "agent_job_publish" ? (
          <Stack spacing={2} sx={{ pt: 1 }}>
            <TextField multiline minRows={10} maxRows={24} label={t("autopilot.jd")} value={edits.jd_text ?? ""}
              onChange={(e) => setEdits({ ...edits, jd_text: e.target.value })} />
            {missingOf(editing).length > 0 && (
              <Typography variant="body2" color="warning.main">
                {t("autopilot.fill_before", { fields: missingOf(editing).map((m) => t(`autopilot.missing.${m}`)).join(", ") })}
              </Typography>
            )}
            <Button variant="contained" color="success" disabled={!(edits.jd_text ?? "").trim()}
              onClick={() => decide(editing, "edit", { ...editing.payload, jd_text: edits.jd_text })}>
              {t("autopilot.approve")}
            </Button>
          </Stack>
          ) : (
          <Stack spacing={2} sx={{ pt: 1 }}>
            <TextField type="date" label={t("autopilot.lwd")} value={edits.last_working_day ?? ""} InputLabelProps={{ shrink: true }}
              onChange={(e) => setEdits({ ...edits, last_working_day: e.target.value })} />
            <TextField type="number" label={t("autopilot.waived")} value={edits.waived_days ?? "0"} inputProps={{ min: 0 }}
              onChange={(e) => setEdits({ ...edits, waived_days: e.target.value })} />
            <Button variant="contained" color="success" disabled={!edits.last_working_day}
              onClick={() => editing && decide(editing, "edit", { ...editing.payload, last_working_day: edits.last_working_day, waived_days: Number(edits.waived_days) || 0 })}>
              {t("autopilot.approve")}
            </Button>
          </Stack>
          )}
        </DialogContent>
      </Dialog>

      <Dialog open={journey !== null} onClose={() => setJourney(null)} maxWidth="sm" fullWidth>
        <DialogTitle>{t(journeyOf === "job" ? "autopilot.journey_title_job" : "autopilot.journey_title")}</DialogTitle>
        <DialogContent>
          {(journey ?? []).length === 0 ? <Typography sx={{ color: f.muted }}>{t("autopilot.empty")}</Typography> : (journey ?? []).map((it) => (
            <Stack key={it.id} direction="row" spacing={1} alignItems="baseline" sx={{ py: 0.75, borderBottom: `1px solid ${f.line}` }}>
              <Chip size="small" color={OUTCOME_COLOR[it.outcome]} label={t(`autopilot.outcome.${it.outcome}`)} />
              <Box sx={{ minWidth: 0 }}>
                <Typography variant="body2">{summaryOf(it)}</Typography>
                <Typography variant="caption" sx={{ color: f.muted }}>{t(`autopilot.agent.${it.agent}`)} · {it.at ? formatDateTime(it.at) : ""}</Typography>
              </Box>
            </Stack>
          ))}
        </DialogContent>
      </Dialog>
    </Box>
  );
}
