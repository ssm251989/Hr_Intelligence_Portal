import { useState } from "react";
import DeleteOutlineIcon from "@mui/icons-material/DeleteOutline";
import MoreVertIcon from "@mui/icons-material/MoreVert";
import PersonRemoveOutlinedIcon from "@mui/icons-material/PersonRemoveOutlined";
import IconButton from "@mui/material/IconButton";
import Menu from "@mui/material/Menu";
import MenuItem from "@mui/material/MenuItem";

import { applicationsApi, extractErrorMessage } from "../api/client";
import { isTerminalApplicationStatus, type CandidateApplicationRow } from "../api/types";
import { useMeBootstrap } from "../bootstrap/MeBootstrapContext";
import { useT } from "../i18n";
import ConfirmDialog from "./ConfirmDialog";
import RemoveCandidateDialog from "./candidates/RemoveCandidateDialog";

// An application can be put on hold from any non-terminal status, resumed only from
// on_hold, and deleted only while still at 'received' (see backend/app/candidates/hold.py
// and applications_router.py delete_application). Outside of those three, there's nothing
// this menu can do -- same "don't render an empty menu" rule as JobsPage's JobActionsMenu.
export default function CandidateActionsMenu({
  row,
  onChanged,
  onDeleted,
  onError,
}: {
  row: CandidateApplicationRow;
  onChanged: (applicationId: string, newStatus: string) => void;
  onDeleted: (applicationId: string) => void;
  onError: (message: string) => void;
}) {
  const [anchorEl, setAnchorEl] = useState<HTMLElement | null>(null);
  const [pending, setPending] = useState(false);
  const [confirmHoldOpen, setConfirmHoldOpen] = useState(false);
  const [confirmDeleteOpen, setConfirmDeleteOpen] = useState(false);
  const [removeOpen, setRemoveOpen] = useState(false);
  const { can } = useMeBootstrap();
  const t = useT();
  // Part 17.15: "Remove candidate" (Recycle bin) for roles with recruitment.candidate.delete
  const canRemove = can("recruitment.candidate.delete") && Boolean(row.candidate_id);

  const canResume = row.status === "on_hold";
  const canHold = !canResume && !isTerminalApplicationStatus(row.status);
  const canDelete = row.status === "received";

  if (!canResume && !canHold && !canDelete && !canRemove) {
    return null;
  }

  const runHoldToggle = async () => {
    setConfirmHoldOpen(false);
    setAnchorEl(null);
    setPending(true);
    try {
      const updated = canResume
        ? await applicationsApi.resume(row.application_id)
        : await applicationsApi.hold(row.application_id);
      onChanged(row.application_id, updated.status);
    } catch (err) {
      onError(extractErrorMessage(err, canResume ? t("candidateActions.resume_failed") : t("candidateActions.hold_failed")));
    } finally {
      setPending(false);
    }
  };

  const runDelete = async () => {
    setConfirmDeleteOpen(false);
    setPending(true);
    try {
      await applicationsApi.delete(row.application_id);
      onDeleted(row.application_id);
    } catch (err) {
      onError(extractErrorMessage(err, t("candidateActions.delete_failed")));
    } finally {
      setPending(false);
    }
  };

  return (
    <>
      <IconButton size="small" onClick={(e) => setAnchorEl(e.currentTarget)} disabled={pending}>
        <MoreVertIcon fontSize="small" />
      </IconButton>
      <Menu anchorEl={anchorEl} open={Boolean(anchorEl)} onClose={() => setAnchorEl(null)}>
        {canResume && <MenuItem onClick={runHoldToggle}>{t("candidateActions.resume")}</MenuItem>}
        {canHold && (
          <MenuItem
            onClick={() => {
              setAnchorEl(null);
              setConfirmHoldOpen(true);
            }}
          >
            {t("candidateActions.hold")}
          </MenuItem>
        )}
        {canDelete && (
          <MenuItem
            onClick={() => {
              setAnchorEl(null);
              setConfirmDeleteOpen(true);
            }}
            sx={{ color: "error.main" }}
          >
            <DeleteOutlineIcon fontSize="small" sx={{ mr: 1 }} />
            {t("candidateActions.delete")}
          </MenuItem>
        )}
        {canRemove && (
          <MenuItem
            onClick={() => {
              setAnchorEl(null);
              setRemoveOpen(true);
            }}
            sx={{ color: "error.main" }}
          >
            <PersonRemoveOutlinedIcon fontSize="small" sx={{ mr: 1 }} />
            {t("removal.action")}
          </MenuItem>
        )}
      </Menu>
      {canRemove && (
        <RemoveCandidateDialog
          open={removeOpen}
          candidateIds={[row.candidate_id]}
          name={row.candidate_name}
          onClose={() => setRemoveOpen(false)}
          onDone={() => {
            setRemoveOpen(false);
            onDeleted(row.application_id);
          }}
        />
      )}

      <ConfirmDialog
        open={confirmHoldOpen}
        title={t("candidateActions.hold_title")}
        message={t("candidateActions.hold_message", { name: row.candidate_name || t("candidateActions.this_candidate"), job: row.job_title })}
        confirmLabel={t("candidateActions.hold")}
        confirming={pending}
        destructive={false}
        onConfirm={runHoldToggle}
        onCancel={() => setConfirmHoldOpen(false)}
      />
      <ConfirmDialog
        open={confirmDeleteOpen}
        title={t("candidateActions.delete_title")}
        message={t("candidateActions.delete_message", { name: row.candidate_name || t("candidateActions.this_candidate"), job: row.job_title })}
        confirmLabel={t("candidateActions.delete_confirm")}
        confirming={pending}
        destructive
        onConfirm={runDelete}
        onCancel={() => setConfirmDeleteOpen(false)}
      />
    </>
  );
}
