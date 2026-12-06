import { useEffect, useState } from "react";
import Alert from "@mui/material/Alert";
import Button from "@mui/material/Button";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import CircularProgress from "@mui/material/CircularProgress";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";

import { extractErrorMessage, hrInboxApi } from "../api/client";
import { useT } from "../i18n";
import type { HrIntegrationRead } from "../api/types";
import ConfirmDialog from "./ConfirmDialog";
import HrMailboxConnectDialog from "./HrMailboxConnectDialog";

// The single shared, org-level HR mailbox every automated HR email sends from and the
// incoming-mail poll reads from -- interview scheduling emails, candidate messages, and
// new-application notifications, across every recruiter, admin-only. Plain SMTP/IMAP
// credentials rather than a Google OAuth connection (universal across providers).
//
// Same Connect/Connected/Disconnect visual pattern as the personal Google/DocuSign/
// LinkedIn IntegrationCard elsewhere on this page -- a status Chip plus a single action
// button when not connected -- except "Connected" here is only ever reached by actually
// validating the credentials (a real test send + IMAP login, see
// HrMailboxConnectDialog), not merely by having saved something that looks filled in.
export default function HrMailboxSettingsCard() {
  const t = useT();
  const [settings, setSettings] = useState<HrIntegrationRead | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [dialogOpen, setDialogOpen] = useState(false);
  const [disconnectOpen, setDisconnectOpen] = useState(false);
  const [disconnecting, setDisconnecting] = useState(false);
  const [disconnectError, setDisconnectError] = useState<string | null>(null);

  const [testEmailTo, setTestEmailTo] = useState("");
  const [sendingTestEmail, setSendingTestEmail] = useState(false);
  const [testEmailResult, setTestEmailResult] = useState<{ ok: boolean; detail: string } | null>(null);

  const [testingImap, setTestingImap] = useState(false);
  const [imapTestResult, setImapTestResult] = useState<{ ok: boolean; detail: string } | null>(null);

  useEffect(() => {
    hrInboxApi
      .getSettings()
      .then(setSettings)
      .catch((err) => setLoadError(extractErrorMessage(err, t("hrMailboxCard.load_failed"))))
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Both sides configured is the only way this ever becomes true post-connect (the dialog
  // validates and saves both together, or reverts both) -- so it doubles correctly as
  // "was actually validated", not just "something is filled in".
  const connected = Boolean(settings?.smtp_configured && settings?.imap_configured);

  const handleDisconnect = async () => {
    setDisconnecting(true);
    setDisconnectError(null);
    try {
      const updated = await hrInboxApi.updateSettings({
        smtp_host: null, smtp_port: null, use_tls: null, smtp_username: null,
        from_address: null, hr_module_email: null, imap_host: null, imap_port: null, use_ssl: null,
      });
      setSettings(updated);
      setDisconnectOpen(false);
      setTestEmailResult(null);
      setImapTestResult(null);
    } catch (err) {
      setDisconnectError(extractErrorMessage(err, t("hrMailboxCard.disconnect_failed")));
    } finally {
      setDisconnecting(false);
    }
  };

  const handleSendTestEmail = async () => {
    if (!testEmailTo.trim()) return;
    setSendingTestEmail(true);
    setTestEmailResult(null);
    try {
      const result = await hrInboxApi.sendTestEmail(testEmailTo.trim());
      setTestEmailResult({ ok: result.sent, detail: result.detail ?? (result.sent ? t("hrMailboxCard.sent") : t("hrMailboxCard.send_failed")) });
    } catch (err) {
      setTestEmailResult({ ok: false, detail: extractErrorMessage(err, t("hrMailboxCard.test_email_failed")) });
    } finally {
      setSendingTestEmail(false);
    }
  };

  const handleTestImapConnection = async () => {
    setTestingImap(true);
    setImapTestResult(null);
    try {
      const result = await hrInboxApi.testImapConnection();
      setImapTestResult({
        ok: result.connected,
        detail: result.detail ?? (result.connected ? t("hrMailboxCard.connected_dot") : t("hrMailboxCard.connect_failed")),
      });
    } catch (err) {
      setImapTestResult({ ok: false, detail: extractErrorMessage(err, t("hrMailboxCard.imap_test_failed")) });
    } finally {
      setTestingImap(false);
    }
  };

  return (
    <Card variant="outlined" sx={{ maxWidth: 560 }}>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          {t("mailbox.one.title")}
        </Typography>
        <Typography variant="body2" color="text.secondary" mb={1}>
          {t("mailbox.one.body")}
        </Typography>
        <Alert severity="info" sx={{ mb: 2 }}>{t("mailbox.one.all_modules")}</Alert>

        {loadError && <Alert severity="error" sx={{ mb: 2 }}>{loadError}</Alert>}

        {loading ? (
          <CircularProgress size={24} />
        ) : (
          <Stack spacing={2}>
            <Stack direction="row" spacing={2} alignItems="center" flexWrap="wrap" useFlexGap>
              <Chip label={connected ? t("hrMailboxCard.connected") : t("hrMailboxCard.not_connected")} color={connected ? "success" : "default"} size="small" />
              {connected && settings?.from_address && (
                <Typography variant="body2" color="text.secondary">
                  {settings.from_address}
                </Typography>
              )}
              {!connected ? (
                <Button size="small" variant="contained" onClick={() => setDialogOpen(true)}>
                  {t("hrMailboxCard.connect")}
                </Button>
              ) : (
                <>
                  <Button size="small" variant="outlined" onClick={() => setDialogOpen(true)}>
                    {t("hrMailboxCard.edit")}
                  </Button>
                  <Button size="small" color="error" onClick={() => setDisconnectOpen(true)}>
                    {t("hrMailboxCard.disconnect")}
                  </Button>
                </>
              )}
            </Stack>

            {disconnectError && (
              <Alert severity="error" onClose={() => setDisconnectError(null)}>
                {disconnectError}
              </Alert>
            )}

            {connected && (
              <Stack direction="row" spacing={2} alignItems="center" flexWrap="wrap" useFlexGap>
                <TextField
                  label={t("hrMailboxCard.send_to")} size="small" value={testEmailTo}
                  onChange={(e) => setTestEmailTo(e.target.value)} sx={{ minWidth: 240 }}
                />
                <Button variant="outlined" onClick={handleSendTestEmail} disabled={sendingTestEmail || !testEmailTo.trim()}>
                  {sendingTestEmail ? t("hrMailboxCard.sending") : t("hrMailboxCard.send_test")}
                </Button>
                <Button variant="outlined" onClick={handleTestImapConnection} disabled={testingImap}>
                  {testingImap ? t("hrMailboxCard.testing") : t("hrMailboxCard.test_imap")}
                </Button>
              </Stack>
            )}
            {testEmailResult && (
              <Alert severity={testEmailResult.ok ? "success" : "error"} onClose={() => setTestEmailResult(null)}>
                {testEmailResult.detail}
              </Alert>
            )}
            {imapTestResult && (
              <Alert severity={imapTestResult.ok ? "success" : "error"} onClose={() => setImapTestResult(null)}>
                {imapTestResult.detail}
              </Alert>
            )}
          </Stack>
        )}
      </CardContent>

      <HrMailboxConnectDialog
        open={dialogOpen}
        mode={connected ? "edit" : "connect"}
        initial={settings}
        onClose={() => setDialogOpen(false)}
        onConnected={(updated) => {
          setSettings(updated);
          setDialogOpen(false);
        }}
      />

      <ConfirmDialog
        open={disconnectOpen}
        title={t("hrMailboxCard.disconnect_title")}
        message={t("hrMailboxCard.disconnect_body")}
        confirmLabel={t("hrMailboxCard.disconnect")}
        confirming={disconnecting}
        onConfirm={handleDisconnect}
        onCancel={() => setDisconnectOpen(false)}
      />
    </Card>
  );
}
