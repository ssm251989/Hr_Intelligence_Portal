import { useEffect, useState } from "react";
import Alert from "@mui/material/Alert";
import Button from "@mui/material/Button";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import List from "@mui/material/List";
import ListItem from "@mui/material/ListItem";
import ListItemText from "@mui/material/ListItemText";
import Typography from "@mui/material/Typography";

import { extractErrorMessage, privacyApi, type BreachRow, type PrivacyRequestRow } from "../api/client";
import { formatDate, formatDateTime } from "../utils/datetime";
import { tOr, useT } from "../i18n";

// Part 13 section E (docs/HRMS_COMPLETE_SPEC.txt): data principal request queue (with SLA
// due dates) and the breach register. Erasure/export/retention actions are backend-complete
// and deliberately require explicit per-request steps (verify -> act).

export default function PrivacyPanel() {
  const t = useT();
  const word = (group: string, code: string) => tOr(`privacyPanel.${group}.${code}`, code.replace(/_/g, " "));
  const [requests, setRequests] = useState<PrivacyRequestRow[]>([]);
  const [breaches, setBreaches] = useState<BreachRow[]>([]);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    privacyApi.requests().then(setRequests).catch((err) => setError(extractErrorMessage(err, t("privacyPanel.load_failed"))));
    privacyApi.breaches().then(setBreaches).catch(() => undefined);
  };
  useEffect(load, []);

  const now = Date.now();
  return (
    <Card sx={{ mt: 3 }}>
      <CardContent>
        <Typography variant="h6" gutterBottom>{t("privacyPanel.title")}</Typography>
        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
        <Typography variant="subtitle1">{t("privacyPanel.requests")}</Typography>
        {requests.length === 0 ? (
          <Typography color="text.secondary">{t("privacyPanel.no_requests")}</Typography>
        ) : (
          <List dense>
            {requests.map((r) => {
              const overdue = new Date(r.due_at).getTime() < now && !["completed", "rejected"].includes(r.status);
              return (
                <ListItem key={r.id} secondaryAction={!r.identity_verified && r.status !== "completed" ? <Button size="small" onClick={() => privacyApi.verify(r.id).then(load)}>{t("privacyPanel.verify")}</Button> : null}>
                  <ListItemText primary={`${word("type", r.type)} · ${r.subject_email}`} secondary={t("privacyPanel.request_line", { status: word("status", r.status), date: formatDate(r.due_at) })} />
                  {overdue && <Chip size="small" color="error" label={t("status.overdue")} sx={{ mr: 1 }} />}
                  {r.legal_hold && <Chip size="small" label={t("privacyPanel.legal_hold")} sx={{ mr: 1 }} />}
                </ListItem>
              );
            })}
          </List>
        )}
        <Typography variant="subtitle1" sx={{ mt: 2 }}>{t("privacyPanel.breaches")}</Typography>
        {breaches.length === 0 ? (
          <Typography color="text.secondary">{t("privacyPanel.no_breaches")}</Typography>
        ) : (
          <List dense>
            {breaches.map((b) => (
              <ListItem key={b.id}>
                <ListItemText primary={b.title} secondary={t("privacyPanel.breach_line", { severity: word("severity", b.severity), status: word("breach_status", b.status), time: formatDateTime(b.detected_at) })} />
              </ListItem>
            ))}
          </List>
        )}
      </CardContent>
    </Card>
  );
}
