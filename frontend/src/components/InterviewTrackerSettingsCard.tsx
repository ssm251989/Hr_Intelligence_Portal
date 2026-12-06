import { useEffect, useState } from "react";
import Alert from "@mui/material/Alert";
import Button from "@mui/material/Button";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import CircularProgress from "@mui/material/CircularProgress";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";

import { extractErrorMessage, interviewSchedulingApi } from "../api/client";
import type { InterviewSchedulingSettingsSaveResult } from "../api/types";
import { useT } from "../i18n";

// Interview Scheduling automation's one-time setup: the absolute path to the Excel tracker
// (Interviewer Pool + Interview Log sheets -- see backend app/interview_scheduling/
// tracker.py) the rest of that feature reads/writes. Same one-time-path-config idiom as
// Part G's Local Import settings, just surfaced here on the Settings page instead of an
// import wizard step, since there's no comparable "wizard" for this feature.
export default function InterviewTrackerSettingsCard() {
  const t = useT();
  const [trackerPath, setTrackerPath] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saveResult, setSaveResult] = useState<InterviewSchedulingSettingsSaveResult | null>(null);

  useEffect(() => {
    interviewSchedulingApi
      .getSettings()
      .then((settings) => setTrackerPath(settings.tracker_path ?? ""))
      .catch(() => {
        // Best-effort prefill -- an empty form is still usable if this fails.
      })
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async () => {
    if (!trackerPath.trim()) {
      setError(t("trackerCard.path_required"));
      return;
    }
    setSaving(true);
    setError(null);
    setSaveResult(null);
    try {
      const result = await interviewSchedulingApi.updateSettings({ tracker_path: trackerPath.trim() });
      setSaveResult(result);
    } catch (err) {
      setError(extractErrorMessage(err, t("trackerCard.save_failed")));
    } finally {
      setSaving(false);
    }
  };

  const columnsAddedEntries = saveResult ? Object.entries(saveResult.validation.columns_added) : [];

  return (
    <Card variant="outlined" sx={{ maxWidth: 480 }}>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          {t("trackerCard.title")}
        </Typography>
        <Typography variant="body2" color="text.secondary" mb={2}>
          {t("trackerCard.intro")}
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {saveResult && (
          <Alert severity="success" sx={{ mb: 2 }} onClose={() => setSaveResult(null)}>
            {saveResult.validation.created ? (
              t("trackerCard.created")
            ) : saveResult.validation.sheets_added.length > 0 || columnsAddedEntries.length > 0 ? (
              <>
                {t("trackerCard.validated")}{" "}
                {saveResult.validation.sheets_added.length > 0 &&
                  `${t("trackerCard.sheets_added", { sheets: saveResult.validation.sheets_added.join(", ") })} `}
                {columnsAddedEntries.map(([sheet, columns]) => `${t("trackerCard.columns_added", { sheet, columns: columns.join(", ") })} `)}
              </>
            ) : (
              t("trackerCard.unchanged")
            )}{" "}
            {t("trackerCard.rows_added", { count: saveResult.interviewer_pool_rows_added, considered: saveResult.interviewer_pool_jobs_considered })}
          </Alert>
        )}

        {loading ? (
          <CircularProgress size={24} />
        ) : (
          <Stack direction="row" spacing={2} alignItems="center" flexWrap="wrap" useFlexGap>
            <TextField
              label={t("trackerCard.path")}
              placeholder={t("trackerCard.path_example")}
              size="small"
              value={trackerPath}
              onChange={(e) => setTrackerPath(e.target.value)}
              sx={{ minWidth: 320, flexGrow: 1 }}
            />
            <Button variant="contained" onClick={handleSave} disabled={saving}>
              {saving ? t("trackerCard.saving") : t("action.save")}
            </Button>
          </Stack>
        )}
      </CardContent>
    </Card>
  );
}
