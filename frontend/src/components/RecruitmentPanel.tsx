import { useEffect, useState } from "react";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import List from "@mui/material/List";
import ListItem from "@mui/material/ListItem";
import ListItemText from "@mui/material/ListItemText";
import MenuItem from "@mui/material/MenuItem";
import Select from "@mui/material/Select";
import Stack from "@mui/material/Stack";
import Tab from "@mui/material/Tab";
import Tabs from "@mui/material/Tabs";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";

import { extractErrorMessage, recruitmentApi, type JobRequisitionRow, type PipelineStageRow, type PipelineTemplateRow } from "../api/client";
import { t as tr, tOr } from "../i18n";
import { pipelineLabel, stageLabel } from "../i18n/stageNames";

// Part 8 (docs/HRMS_COMPLETE_SPEC.txt): configurable pipeline, job requisitions,
// interviewer availability, offer components -- scoped down the same way every other
// part's admin surface has been (plain lists + simple forms). The full Kanban pipeline
// board, drag-drop stage editor, and CTC breakup builder UI are real, tested backend
// capabilities without a frontend yet -- see docs/build_log.md's own Part 8 note.

function PipelineTab() {
  const [templates, setTemplates] = useState<PipelineTemplateRow[]>([]);
  const [templateId, setTemplateId] = useState("");
  const [stages, setStages] = useState<PipelineStageRow[]>([]);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    recruitmentApi
      .pipelineTemplates()
      .then((rows) => {
        setTemplates(rows);
        const defaultTemplate = rows.find((t) => t.is_default) || rows[0];
        if (defaultTemplate) setTemplateId(defaultTemplate.id);
      })
      .catch((err) => setError(extractErrorMessage(err, tr("recruitmentPanel.load_templates_failed"))));
  };

  useEffect(load, []);

  useEffect(() => {
    if (!templateId) return;
    recruitmentApi
      .pipelineStages(templateId)
      .then(setStages)
      .catch((err) => setError(extractErrorMessage(err, tr("recruitmentPanel.load_stages_failed"))));
  }, [templateId]);

  const handleSeedDefault = async () => {
    try {
      await recruitmentApi.seedDefaultPipelineTemplate();
      load();
    } catch (err) {
      setError(extractErrorMessage(err, tr("recruitmentPanel.seed_failed")));
    }
  };

  return (
    <Box>
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}
      <Stack direction="row" spacing={1} mb={2} alignItems="center">
        <Select size="small" value={templateId} onChange={(e) => setTemplateId(e.target.value)} sx={{ minWidth: 240 }}>
          {templates.map((t) => (
            <MenuItem key={t.id} value={t.id}>
              {pipelineLabel(t.name)} {t.is_default ? tr("recruitmentPanel.default") : ""}
            </MenuItem>
          ))}
        </Select>
        {templates.length === 0 && (
          <Button size="small" variant="contained" onClick={handleSeedDefault}>
            {tr("recruitmentPanel.seed")}
          </Button>
        )}
      </Stack>
      <List dense disablePadding>
        {stages.map((s) => (
          <ListItem key={s.id} divider>
            <ListItemText
              primary={
                <Stack direction="row" spacing={1} alignItems="center">
                  <Typography variant="body2">{stageLabel(s)}</Typography>
                  <Chip label={tOr(`recruitmentPanel.category.${s.category}`, s.category)} size="small" variant="outlined" />
                </Stack>
              }
              secondary={s.code}
            />
          </ListItem>
        ))}
      </List>
    </Box>
  );
}

function RequisitionsTab() {
  const [requisitions, setRequisitions] = useState<JobRequisitionRow[]>([]);
  const [title, setTitle] = useState("");
  const [headcount, setHeadcount] = useState("1");
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    recruitmentApi
      .requisitions()
      .then(setRequisitions)
      .catch((err) => setError(extractErrorMessage(err, tr("recruitmentPanel.load_reqs_failed"))));
  };

  useEffect(load, []);

  const handleCreate = async () => {
    if (!title) return;
    try {
      await recruitmentApi.createRequisition({ title, headcount: Number(headcount) || 1 });
      setTitle("");
      setHeadcount("1");
      load();
    } catch (err) {
      setError(extractErrorMessage(err, tr("recruitmentPanel.create_req_failed")));
    }
  };

  const handleRequestApproval = async (id: string) => {
    try {
      await recruitmentApi.requestRequisitionApproval(id);
      load();
    } catch (err) {
      setError(extractErrorMessage(err, tr("recruitmentPanel.request_approval_failed")));
    }
  };

  return (
    <Box>
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}
      <Stack direction="row" spacing={1} mb={2}>
        <TextField size="small" label={tr("recruitmentPanel.title")} value={title} onChange={(e) => setTitle(e.target.value)} />
        <TextField size="small" label={tr("recruitmentPanel.headcount")} type="number" value={headcount} onChange={(e) => setHeadcount(e.target.value)} sx={{ width: 120 }} />
        <Button size="small" variant="contained" onClick={handleCreate} disabled={!title}>
          {tr("recruitmentPanel.create_req")}
        </Button>
      </Stack>
      <List dense disablePadding>
        {requisitions.map((r) => (
          <ListItem key={r.id} divider secondaryAction={r.status === "draft" && <Button size="small" onClick={() => handleRequestApproval(r.id)}>{tr("recruitmentPanel.request_approval")}</Button>}>
            <ListItemText
              primary={
                <Stack direction="row" spacing={1} alignItems="center">
                  <Typography variant="body2">{r.title}</Typography>
                  <Chip label={tOr(`recruitmentPanel.req_status.${r.status}`, r.status)} size="small" />
                  <Chip label={`x${r.headcount}`} size="small" variant="outlined" />
                </Stack>
              }
            />
          </ListItem>
        ))}
        {requisitions.length === 0 && (
          <Typography variant="body2" color="text.secondary">
            {tr("recruitmentPanel.no_reqs")}
          </Typography>
        )}
      </List>
    </Box>
  );
}

function AvailabilityAndCtcTab() {
  const [interviewerEmail, setInterviewerEmail] = useState("");
  const [interviewerName, setInterviewerName] = useState("");
  const [componentCode, setComponentCode] = useState("");
  const [componentValue, setComponentValue] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState<string | null>(null);

  const handleAddAvailability = async () => {
    if (!interviewerEmail) return;
    try {
      await recruitmentApi.upsertInterviewerAvailability({ interviewer_email: interviewerEmail, interviewer_name: interviewerName || undefined });
      setSaved(tr("recruitmentPanel.availability_saved", { email: interviewerEmail }));
      setInterviewerEmail("");
      setInterviewerName("");
    } catch (err) {
      setError(extractErrorMessage(err, tr("recruitmentPanel.availability_failed")));
    }
  };

  const handleAddComponent = async () => {
    if (!componentCode || !componentValue) return;
    try {
      await recruitmentApi.createOfferComponent({ code: componentCode, name: componentCode, type: "fixed", value: Number(componentValue) });
      setSaved(tr("recruitmentPanel.component_added", { code: componentCode }));
      setComponentCode("");
      setComponentValue("");
    } catch (err) {
      setError(extractErrorMessage(err, tr("recruitmentPanel.component_failed")));
    }
  };

  return (
    <Box>
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}
      {saved && (
        <Alert severity="success" sx={{ mb: 2 }} onClose={() => setSaved(null)}>
          {saved}
        </Alert>
      )}
      <Typography variant="subtitle2" mb={1}>
        {tr("recruitmentPanel.availability_title")}
      </Typography>
      <Stack direction="row" spacing={1} mb={3}>
        <TextField size="small" label={tr("recruitmentPanel.interviewer_email")} value={interviewerEmail} onChange={(e) => setInterviewerEmail(e.target.value)} />
        <TextField size="small" label={tr("recruitmentPanel.name")} value={interviewerName} onChange={(e) => setInterviewerName(e.target.value)} />
        <Button size="small" variant="contained" onClick={handleAddAvailability} disabled={!interviewerEmail}>
          {tr("action.save")}
        </Button>
      </Stack>

      <Typography variant="subtitle2" mb={1}>
        {tr("recruitmentPanel.ctc_title")}
      </Typography>
      <Stack direction="row" spacing={1}>
        <TextField size="small" label={tr("recruitmentPanel.code")} value={componentCode} onChange={(e) => setComponentCode(e.target.value)} />
        <TextField size="small" label={tr("recruitmentPanel.amount")} type="number" value={componentValue} onChange={(e) => setComponentValue(e.target.value)} />
        <Button size="small" variant="contained" onClick={handleAddComponent} disabled={!componentCode || !componentValue}>
          {tr("recruitmentPanel.add_component")}
        </Button>
      </Stack>
    </Box>
  );
}

const TABS = ["Pipeline", "Requisitions", "Availability & CTC"] as const;

/** Part 16.3: `only` shows a single tab (one Settings sub-page) without the tab bar. */
const TAB_KEY: Record<(typeof TABS)[number], string> = { Pipeline: "hiringtabs.pipeline", Requisitions: "hiringtabs.requests", "Availability & CTC": "hiringtabs.availability" };

// Part 18.22: `only` always wins (the tab used to be kept in state, so two Settings pages that
// reuse this component showed the same tab); `tabs` shows a chosen set with a tab bar.
export default function RecruitmentPanel({ only, tabs }: { only?: (typeof TABS)[number]; tabs?: (typeof TABS)[number][] } = {}) {
  const shown = tabs ?? [...TABS];
  const [picked, setTab] = useState<(typeof TABS)[number]>(shown[0]);
  const tab = only ?? (shown.includes(picked) ? picked : shown[0]);

  return (
    <Card variant="outlined">
      <CardContent>
        <Typography variant="h6" mb={1}>
          {tr("settings.hiring.title")}
        </Typography>
        <Typography variant="body2" color="text.secondary" mb={2}>
          {tr("settings.hiring.intro")}
        </Typography>
        {!only && shown.length > 1 && (<Tabs value={tab} onChange={(_e, value) => setTab(value)} sx={{ mb: 2 }}>
          {shown.map((t) => (
            <Tab key={t} label={tr(TAB_KEY[t])} value={t} />
          ))}
        </Tabs>)}
        {tab === "Pipeline" && <PipelineTab />}
        {tab === "Requisitions" && <RequisitionsTab />}
        {tab === "Availability & CTC" && <AvailabilityAndCtcTab />}
      </CardContent>
    </Card>
  );
}
