import { useEffect, useState } from "react";
import Alert from "@mui/material/Alert";
import Button from "@mui/material/Button";
import Checkbox from "@mui/material/Checkbox";
import Dialog from "@mui/material/Dialog";
import DialogActions from "@mui/material/DialogActions";
import DialogContent from "@mui/material/DialogContent";
import DialogTitle from "@mui/material/DialogTitle";
import Divider from "@mui/material/Divider";
import FormControlLabel from "@mui/material/FormControlLabel";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";

import { extractErrorMessage, hrInboxApi } from "../api/client";
import type { HrIntegrationRead, HrMailboxValidateRequest } from "../api/types";
import { t as tr } from "../i18n";

// Collects the SMTP+IMAP field set (backend app/schemas/hr_integration.py
// HrIntegrationUpdate/HrMailboxValidateRequest) and validates it for real -- a test email
// send AND an IMAP login, via POST /hr-inbox/settings/validate -- BEFORE ever calling
// PUT /hr-inbox/settings to save it. Nothing is persisted until both checks pass, so a
// failed attempt (wrong password, unreachable host, whatever) can never overwrite --
// and thus never risks losing -- a previously-working saved config, including an
// existing password when editing.
export default function HrMailboxConnectDialog({
  open,
  mode,
  initial,
  onClose,
  onConnected,
}: {
  open: boolean;
  mode: "connect" | "edit";
  initial: HrIntegrationRead | null;
  onClose: () => void;
  onConnected: (updated: HrIntegrationRead) => void;
}) {
  const hasExistingPassword = Boolean(initial?.smtp_configured);

  const [smtpHost, setSmtpHost] = useState("");
  const [smtpPort, setSmtpPort] = useState("");
  const [useTls, setUseTls] = useState(true);
  const [smtpUsername, setSmtpUsername] = useState("");
  const [smtpPassword, setSmtpPassword] = useState("");
  const [fromAddress, setFromAddress] = useState("");
  const [hrModuleEmail, setHrModuleEmail] = useState("");
  const [imapHost, setImapHost] = useState("");
  const [imapPort, setImapPort] = useState("");
  const [useSsl, setUseSsl] = useState(true);

  const [submitting, setSubmitting] = useState(false);
  const [submitStage, setSubmitStage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Re-seeds from `initial` only at the moment the dialog opens -- not on every `initial`
  // change while it's already open and the admin is mid-edit, which a background settings
  // refresh elsewhere could otherwise trigger and stomp on what they're typing.
  useEffect(() => {
    if (!open) return;
    setSmtpHost(initial?.smtp_host ?? "");
    setSmtpPort(initial?.smtp_port != null ? String(initial.smtp_port) : "");
    setUseTls(initial?.use_tls ?? true);
    setSmtpUsername(initial?.smtp_username ?? "");
    setSmtpPassword("");
    setFromAddress(initial?.from_address ?? "");
    setHrModuleEmail(initial?.hr_module_email ?? "");
    setImapHost(initial?.imap_host ?? "");
    setImapPort(initial?.imap_port != null ? String(initial.imap_port) : "");
    setUseSsl(initial?.use_ssl ?? true);
    setError(null);
    setSubmitStage(null);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  const missingRequiredField =
    !smtpHost.trim() || !smtpPort.trim() || !smtpUsername.trim() ||
    !imapHost.trim() || !imapPort.trim() || (!hasExistingPassword && !smtpPassword.trim());

  const handleSubmit = async () => {
    if (missingRequiredField) {
      setError(hasExistingPassword ? tr("hrMailboxDialog.fill_required") : tr("hrMailboxDialog.fill_required_pw"));
      return;
    }
    setSubmitting(true);
    setError(null);

    const fields: HrMailboxValidateRequest = {
      smtp_host: smtpHost.trim(),
      smtp_port: Number(smtpPort),
      use_tls: useTls,
      smtp_username: smtpUsername.trim(),
      from_address: fromAddress.trim() || null,
      hr_module_email: hrModuleEmail.trim() || null,
      imap_host: imapHost.trim(),
      imap_port: Number(imapPort),
      use_ssl: useSsl,
    };
    // Blank means "use the currently-stored password" -- both for validating (see the
    // backend's fallback in POST .../validate) and, further down, for saving (PUT leaves
    // smtp_password untouched when it's omitted from the body).
    if (smtpPassword.trim()) {
      fields.smtp_password = smtpPassword.trim();
    }

    try {
      setSubmitStage(tr("hrMailboxDialog.stage_sending"));
      const result = await hrInboxApi.validateSettings(fields);

      if (!result.smtp_ok || !result.imap_ok) {
        const failures = [
          !result.smtp_ok && tr("hrMailboxDialog.smtp_failed", { error: result.smtp_error || tr("hrMailboxDialog.failed") }),
          !result.imap_ok && tr("hrMailboxDialog.imap_failed", { error: result.imap_error || tr("hrMailboxDialog.failed") }),
        ].filter(Boolean);
        setError(failures.join(" — "));
        return;
      }

      setSubmitStage(tr("hrMailboxDialog.stage_saving"));
      const saved = await hrInboxApi.updateSettings(fields);
      onConnected(saved);
    } catch (err) {
      setError(extractErrorMessage(err, tr("hrMailboxDialog.validate_failed")));
    } finally {
      setSubmitting(false);
      setSubmitStage(null);
    }
  };

  return (
    <Dialog open={open} onClose={submitting ? undefined : onClose} maxWidth="sm" fullWidth>
      <DialogTitle>{mode === "edit" ? tr("hrMailboxDialog.title_edit") : tr("hrMailboxDialog.title_connect")}</DialogTitle>
      <DialogContent>
        <Typography variant="body2" color="text.secondary" mb={2}>
          {mode === "edit" ? tr("hrMailboxDialog.intro_edit") : tr("hrMailboxDialog.intro_connect")}
        </Typography>

        <Stack spacing={2}>
          <Typography variant="subtitle2">{tr("hrMailboxDialog.outgoing")}</Typography>
          <Stack direction="row" spacing={2} flexWrap="wrap" useFlexGap>
            <TextField
              label={tr("hrMailboxDialog.smtp_host")} size="small" value={smtpHost} onChange={(e) => setSmtpHost(e.target.value)}
              sx={{ minWidth: 220, flexGrow: 1 }} required
            />
            <TextField
              label={tr("hrMailboxDialog.smtp_port")} size="small" type="number" value={smtpPort}
              onChange={(e) => setSmtpPort(e.target.value)} sx={{ minWidth: 120 }} required
            />
            <FormControlLabel
              control={<Checkbox checked={useTls} onChange={(e) => setUseTls(e.target.checked)} />}
              label={tr("hrMailboxDialog.use_tls")}
            />
          </Stack>
          <Stack direction="row" spacing={2} flexWrap="wrap" useFlexGap>
            <TextField
              label={tr("hrMailboxDialog.username")} size="small" value={smtpUsername} onChange={(e) => setSmtpUsername(e.target.value)}
              sx={{ minWidth: 220, flexGrow: 1 }} required
            />
            <TextField
              label={tr("hrMailboxDialog.password")} size="small" type="password" value={smtpPassword}
              placeholder={hasExistingPassword ? tr("hrMailboxDialog.password_keep") : ""}
              onChange={(e) => setSmtpPassword(e.target.value)} sx={{ minWidth: 220, flexGrow: 1 }}
              required={!hasExistingPassword}
            />
          </Stack>
          <Stack direction="row" spacing={2} flexWrap="wrap" useFlexGap>
            <TextField
              label={tr("hrMailboxDialog.from_address")} size="small" value={fromAddress} onChange={(e) => setFromAddress(e.target.value)}
              sx={{ minWidth: 220, flexGrow: 1 }}
            />
            <TextField
              label={tr("hrMailboxDialog.hr_email")} size="small" value={hrModuleEmail}
              onChange={(e) => setHrModuleEmail(e.target.value)} sx={{ minWidth: 260, flexGrow: 1 }}
              helperText={tr("hrMailboxDialog.hr_email_hint")}
            />
          </Stack>

          <Divider />

          <Typography variant="subtitle2">{tr("hrMailboxDialog.incoming")}</Typography>
          <Typography variant="body2" color="text.secondary">
            {tr("hrMailboxDialog.incoming_hint")}
          </Typography>
          <Stack direction="row" spacing={2} flexWrap="wrap" useFlexGap>
            <TextField
              label={tr("hrMailboxDialog.imap_host")} size="small" value={imapHost} onChange={(e) => setImapHost(e.target.value)}
              sx={{ minWidth: 220, flexGrow: 1 }} required
            />
            <TextField
              label={tr("hrMailboxDialog.imap_port")} size="small" type="number" value={imapPort}
              onChange={(e) => setImapPort(e.target.value)} sx={{ minWidth: 120 }} required
            />
            <FormControlLabel
              control={<Checkbox checked={useSsl} onChange={(e) => setUseSsl(e.target.checked)} />}
              label={tr("hrMailboxDialog.use_ssl")}
            />
          </Stack>

          {error && <Alert severity="error">{error}</Alert>}
        </Stack>
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose} disabled={submitting}>
          {tr("action.cancel")}
        </Button>
        <Button variant="contained" onClick={handleSubmit} disabled={submitting}>
          {submitting ? submitStage || tr("hrMailboxDialog.working") : mode === "edit" ? tr("hrMailboxDialog.save_verify") : tr("hrMailboxDialog.connect")}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
