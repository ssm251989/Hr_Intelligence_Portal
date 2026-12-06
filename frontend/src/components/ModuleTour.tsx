import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";
import Button from "@mui/material/Button";
import Dialog from "@mui/material/Dialog";
import DialogActions from "@mui/material/DialogActions";
import DialogContent from "@mui/material/DialogContent";
import DialogTitle from "@mui/material/DialogTitle";
import IconButton from "@mui/material/IconButton";
import MobileStepper from "@mui/material/MobileStepper";
import Tooltip from "@mui/material/Tooltip";
import Typography from "@mui/material/Typography";
import HelpOutlineIcon from "@mui/icons-material/HelpOutline";

import { useT } from "../i18n";

// Part 14 section 11 (docs/HRMS_COMPLETE_SPEC.txt): a short tour the first time someone opens
// a module, replayable from the "?" button. Deliberately dependency-free (a dialog stepper,
// not a spotlight library) -- L-V4's react-joyride spotlight tours with clips are a later
// upgrade (see docs/build_log.md Part 14). "Seen" is a per-browser UI preference.

// Part 35: title and body are text keys (moduleTour.*), looked up when shown.
interface TourStep {
  title: string;
  body: string;
}

const TOURS: { prefix: string; id: string; steps: TourStep[] }[] = [
  { prefix: "/setup", id: "setup", steps: [
    { title: "moduleTour.setup.1_title", body: "moduleTour.setup.1_body" },
    { title: "moduleTour.setup.2_title", body: "moduleTour.setup.2_body" },
  ] },
  { prefix: "/approvals", id: "inbox", steps: [
    { title: "moduleTour.inbox.1_title", body: "moduleTour.inbox.1_body" },
    { title: "moduleTour.inbox.2_title", body: "moduleTour.inbox.2_body" },
  ] },
  { prefix: "/reports", id: "reports", steps: [
    { title: "moduleTour.reports.1_title", body: "moduleTour.reports.1_body" },
    { title: "moduleTour.reports.2_title", body: "moduleTour.reports.2_body" },
  ] },
  { prefix: "/settings", id: "settings", steps: [
    { title: "moduleTour.settings.1_title", body: "moduleTour.settings.1_body" },
  ] },
];

const SEEN_KEY = "hrms.tours.seen";

function seen(): string[] {
  try {
    return JSON.parse(localStorage.getItem(SEEN_KEY) || "[]");
  } catch {
    return [];
  }
}

function markSeen(id: string) {
  try {
    localStorage.setItem(SEEN_KEY, JSON.stringify([...new Set([...seen(), id])]));
  } catch {
    /* storage unavailable: the tour just shows again next time */
  }
}

export default function ModuleTour() {
  const location = useLocation();
  const tour = TOURS.find((x) => location.pathname.startsWith(x.prefix));
  const t = useT();
  const [open, setOpen] = useState(false);
  const [step, setStep] = useState(0);

  useEffect(() => {
    setStep(0);
    setOpen(Boolean(tour && !seen().includes(tour.id)));
  }, [tour?.id]);

  if (!tour) return null;
  const close = () => {
    markSeen(tour.id);
    setOpen(false);
  };
  const current = tour.steps[step];

  return (
    <>
      <Tooltip title={t("moduleTour.tooltip")}>
        <IconButton color="inherit" aria-label={t("moduleTour.aria")} onClick={() => { setStep(0); setOpen(true); }}>
          <HelpOutlineIcon />
        </IconButton>
      </Tooltip>
      <Dialog open={open} onClose={close} maxWidth="xs" fullWidth aria-labelledby="tour-title">
        <DialogTitle id="tour-title">{t(current.title)}</DialogTitle>
        <DialogContent>
          <Typography>{t(current.body)}</Typography>
        </DialogContent>
        <MobileStepper variant="dots" steps={tour.steps.length} position="static" activeStep={step} backButton={null} nextButton={null} sx={{ justifyContent: "center" }} />
        <DialogActions>
          <Button onClick={close}>{step === tour.steps.length - 1 ? t("action.done") : t("action.skip")}</Button>
          {step < tour.steps.length - 1 && <Button variant="contained" onClick={() => setStep(step + 1)}>{t("action.next")}</Button>}
        </DialogActions>
      </Dialog>
    </>
  );
}
