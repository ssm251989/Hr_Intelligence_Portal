import { useEffect, useState } from "react";
import { Link as RouterLink } from "react-router-dom";
import Alert from "@mui/material/Alert";
import Button from "@mui/material/Button";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import LinearProgress from "@mui/material/LinearProgress";
import List from "@mui/material/List";
import ListItem from "@mui/material/ListItem";
import ListItemText from "@mui/material/ListItemText";
import Stack from "@mui/material/Stack";
import Tooltip from "@mui/material/Tooltip";
import Typography from "@mui/material/Typography";

import { experienceApi, type HealthIssue, type SetupProgress } from "../api/client";
import { useMeBootstrap } from "../bootstrap/MeBootstrapContext";
import { useT } from "../i18n";
import { issueText, serverText } from "../i18n/serverText";

// Part 14 sections 1-2 / L-A3: on the admin home, the setup checklist stays until setup is
// 100%, and configuration-health problems (errors first) are always listed with a direct
// link to the page that fixes each one. Hidden for anyone who can't configure settings.

export default function AdminHomeChecklist() {
  const { can } = useMeBootstrap();
  const [progress, setProgress] = useState<SetupProgress | null>(null);
  const [issues, setIssues] = useState<HealthIssue[]>([]);
  const allowed = can("platform.settings.configure");
  const t = useT();
  // Part 18.3: "Re-check now" really tests every connection, then refreshes the list
  const [rechecking, setRechecking] = useState(false);
  const [checkedAt, setCheckedAt] = useState<string | null>(null);
  const recheck = async () => {
    setRechecking(true);
    try {
      const r = await experienceApi.configHealthRecheck();
      setIssues(r.issues);
      setCheckedAt(r.checked_at);
    } catch {
      /* keep the last list */
    } finally {
      setRechecking(false);
    }
  };

  // fix 2026-10-05: "Ignore this" -- hide a check the company doesn't need (undo: Settings > Data > System health)
  const ignore = async (key: string) => {
    try {
      setIssues((await experienceApi.configHealthIgnore(key, true)).issues);
    } catch {
      /* keep the list */
    }
  };

  useEffect(() => {
    if (!allowed) return;
    experienceApi.setupProgress().then(setProgress).catch(() => undefined);
    experienceApi.configHealth().then((r) => setIssues(r.issues)).catch(() => undefined);
  }, [allowed]);

  if (!allowed || (!progress && issues.length === 0) || (progress?.complete && issues.length === 0)) return null;

  return (
    <Stack spacing={2} sx={{ mb: 3 }}>
      {progress && !progress.complete && (
        <Card>
          <CardContent>
            <Stack direction="row" justifyContent="space-between" alignItems="center">
              <Typography variant="h6">{t("setupcheck.title", { pct: progress.percent })}</Typography>
              <Button component={RouterLink} to="/setup" variant="contained">{t("setupcheck.continue")}</Button>
            </Stack>
            <LinearProgress variant="determinate" value={progress.percent} sx={{ my: 1 }} aria-label={t("setupcheck.progress")} />
            <List dense>
              {progress.steps.filter((s) => !s.done).slice(0, 4).map((s) => (
                <ListItem key={s.step} secondaryAction={<Button size="small" component={RouterLink} to={s.fix_path}>{t("setupcheck.open")}</Button>}>
                  {/* H2 (Part 27): human step names, not the raw keys */}
                  <ListItemText primary={t(`setupcheck.step.${s.step}`) === `setupcheck.step.${s.step}` ? s.step.replace(/_/g, " ") : t(`setupcheck.step.${s.step}`)} secondary={serverText(s.detail_key, null, s.detail, s.detail_vars)} />
                </ListItem>
              ))}
            </List>
          </CardContent>
        </Card>
      )}
      {issues.length > 0 && (
        <Card>
          <CardContent>
            <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 1 }} flexWrap="wrap" gap={1}>
              <Typography variant="h6">{t("health.title")}</Typography>
              <Stack direction="row" spacing={1} alignItems="center">
                {checkedAt && <Typography variant="caption" color="text.secondary">{t("health.checked_at", { time: new Date(checkedAt).toLocaleTimeString() })}</Typography>}
                <Button size="small" variant="outlined" onClick={recheck} disabled={rechecking}>{rechecking ? t("health.rechecking") : t("health.recheck")}</Button>
              </Stack>
            </Stack>
            {issues.slice(0, 6).map((issue, i) => (
              <Alert key={`${issue.code}-${i}`} severity={issue.severity} sx={{ mb: 1 }}
                action={(
                  <Stack direction="row" spacing={0.5} alignItems="center">
                    {issue.fix_path && <Button size="small" component={RouterLink} to={issue.fix_path} variant="contained">{issue.action_label ? issueText(issue, "action") : t("setupcheck.fix")}</Button>}
                    {issue.key && (
                      <Tooltip title={t("health.ignore.hint")}>
                        <Button size="small" color="inherit" onClick={() => ignore(issue.key as string)}>{t("health.ignore")}</Button>
                      </Tooltip>
                    )}
                  </Stack>
                )}>
                <strong>{issueText(issue, "message")}</strong> {issueText(issue, "fix")}
              </Alert>
            ))}
            {issues.length > 6 && <Typography variant="caption" color="text.secondary">{t("setupcheck.more", { count: issues.length - 6 })}</Typography>}
          </CardContent>
        </Card>
      )}
    </Stack>
  );
}
