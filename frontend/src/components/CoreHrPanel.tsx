import { useEffect, useState } from "react";
import Alert from "@mui/material/Alert";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import Chip from "@mui/material/Chip";
import CircularProgress from "@mui/material/CircularProgress";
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

import { coreHrApi, extractErrorMessage, type DepartmentRow, type EmployeeRow, type PositionRow } from "../api/client";
import { t as tr, tOr } from "../i18n";

// Part 7 (docs/HRMS_COMPLETE_SPEC.txt): org model + employee master, scoped down the same
// way every other part's admin surface has been -- plain lists + simple create forms, a
// masked-reveal control for encrypted PII. Deliberately NOT the spec's own drag-drop org
// builder, full ESS/MSS self-service pages, or letter/import wizard UI -- see
// docs/build_log.md's own Part 7 note.

const ENCRYPTED_FIELDS = ["pan", "aadhaar", "passport", "bank_account"] as const;

function EmployeesTab() {
  const [employees, setEmployees] = useState<EmployeeRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [revealField, setRevealField] = useState<Record<string, string>>({});
  const [revealTarget, setRevealTarget] = useState<Record<string, (typeof ENCRYPTED_FIELDS)[number]>>({});

  const load = () => {
    setLoading(true);
    coreHrApi
      .employees()
      .then(setEmployees)
      .catch((err) => setError(extractErrorMessage(err, tr("coreHrPanel.load_employees_failed"))))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const handleCreate = async () => {
    if (!firstName) return;
    try {
      await coreHrApi.createEmployee({ first_name: firstName, last_name: lastName || undefined });
      setFirstName("");
      setLastName("");
      load();
    } catch (err) {
      setError(extractErrorMessage(err, tr("coreHrPanel.create_employee_failed")));
    }
  };

  const handleReveal = async (employeeId: string) => {
    const field = revealTarget[employeeId] || "pan";
    try {
      const { value } = await coreHrApi.revealEncryptedField(employeeId, field);
      setRevealField((prev) => ({ ...prev, [employeeId]: value || tr("coreHrPanel.not_set") }));
    } catch (err) {
      setError(extractErrorMessage(err, tr("coreHrPanel.reveal_failed")));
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
        <TextField size="small" label={tr("coreHrPanel.first_name")} value={firstName} onChange={(e) => setFirstName(e.target.value)} />
        <TextField size="small" label={tr("coreHrPanel.last_name")} value={lastName} onChange={(e) => setLastName(e.target.value)} />
        <Button size="small" variant="contained" onClick={handleCreate} disabled={!firstName}>
          {tr("coreHrPanel.add_employee")}
        </Button>
      </Stack>
      {loading ? (
        <CircularProgress size={24} />
      ) : (
        <List dense disablePadding>
          {employees.map((e) => (
            <ListItem key={e.id} divider alignItems="flex-start">
              <ListItemText
                primary={
                  <Stack direction="row" spacing={1} alignItems="center">
                    <Typography variant="body2">
                      {e.first_name} {e.last_name || ""}
                    </Typography>
                    <Chip label={e.employee_code} size="small" variant="outlined" />
                    <Chip label={tOr(`coreHrPanel.emp_status.${e.status}`, e.status)} size="small" />
                  </Stack>
                }
                secondary={
                  <Stack direction="row" spacing={1} alignItems="center" mt={0.5}>
                    <Select size="small" value={revealTarget[e.id] || "pan"} onChange={(ev) => setRevealTarget((prev) => ({ ...prev, [e.id]: ev.target.value as (typeof ENCRYPTED_FIELDS)[number] }))}>
                      {ENCRYPTED_FIELDS.map((f) => (
                        <MenuItem key={f} value={f}>
                          {tr(`coreHrPanel.field.${f}`)}
                        </MenuItem>
                      ))}
                    </Select>
                    <Button size="small" onClick={() => handleReveal(e.id)}>
                      {tr("coreHrPanel.reveal")}
                    </Button>
                    {revealField[e.id] && <Typography variant="caption">{revealField[e.id]}</Typography>}
                  </Stack>
                }
              />
            </ListItem>
          ))}
          {employees.length === 0 && (
            <Typography variant="body2" color="text.secondary">
              {tr("coreHrPanel.no_employees")}
            </Typography>
          )}
        </List>
      )}
    </Box>
  );
}

function OrgTab() {
  const [departments, setDepartments] = useState<DepartmentRow[]>([]);
  const [positions, setPositions] = useState<PositionRow[]>([]);
  const [deptName, setDeptName] = useState("");
  const [posCode, setPosCode] = useState("");
  const [posTitle, setPosTitle] = useState("");
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    Promise.all([coreHrApi.departments(), coreHrApi.positions()])
      .then(([d, p]) => {
        setDepartments(d);
        setPositions(p);
      })
      .catch((err) => setError(extractErrorMessage(err, tr("coreHrPanel.load_org_failed"))));
  };

  useEffect(load, []);

  const handleCreateDepartment = async () => {
    if (!deptName) return;
    try {
      await coreHrApi.createDepartment({ name: deptName });
      setDeptName("");
      load();
    } catch (err) {
      setError(extractErrorMessage(err, tr("coreHrPanel.create_department_failed")));
    }
  };

  const handleCreatePosition = async () => {
    if (!posCode || !posTitle) return;
    try {
      await coreHrApi.createPosition({ code: posCode, title: posTitle });
      setPosCode("");
      setPosTitle("");
      load();
    } catch (err) {
      setError(extractErrorMessage(err, tr("coreHrPanel.create_position_failed")));
    }
  };

  return (
    <Box>
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}
      <Typography variant="subtitle2" mb={1}>
        {tr("coreHrPanel.departments")}
      </Typography>
      <Stack direction="row" spacing={1} mb={2}>
        <TextField size="small" label={tr("coreHrPanel.name")} value={deptName} onChange={(e) => setDeptName(e.target.value)} />
        <Button size="small" variant="contained" onClick={handleCreateDepartment} disabled={!deptName}>
          {tr("coreHrPanel.add_department")}
        </Button>
      </Stack>
      <List dense disablePadding sx={{ mb: 2 }}>
        {departments.map((d) => (
          <ListItem key={d.id} divider>
            <ListItemText primary={d.name} />
          </ListItem>
        ))}
      </List>

      <Typography variant="subtitle2" mb={1}>
        {tr("coreHrPanel.positions")}
      </Typography>
      <Stack direction="row" spacing={1} mb={2}>
        <TextField size="small" label={tr("coreHrPanel.code")} value={posCode} onChange={(e) => setPosCode(e.target.value)} />
        <TextField size="small" label={tr("coreHrPanel.title")} value={posTitle} onChange={(e) => setPosTitle(e.target.value)} />
        <Button size="small" variant="contained" onClick={handleCreatePosition} disabled={!posCode || !posTitle}>
          {tr("coreHrPanel.add_position")}
        </Button>
      </Stack>
      <List dense disablePadding>
        {positions.map((p) => (
          <ListItem key={p.id} divider>
            <ListItemText
              primary={
                <Stack direction="row" spacing={1} alignItems="center">
                  <Typography variant="body2">{p.title}</Typography>
                  <Chip label={p.code} size="small" variant="outlined" />
                  <Chip label={tOr(`coreHrPanel.pos_status.${p.status}`, p.status)} size="small" color={p.status === "vacant" ? "default" : "success"} />
                </Stack>
              }
            />
          </ListItem>
        ))}
        {positions.length === 0 && (
          <Typography variant="body2" color="text.secondary">
            {tr("coreHrPanel.no_positions")}
          </Typography>
        )}
      </List>
    </Box>
  );
}

const TABS = ["Employees", "Org"] as const;

/** Part 16.3: `only` shows a single tab (one Settings sub-page) without the tab bar. */
export default function CoreHrPanel({ only }: { only?: (typeof TABS)[number] } = {}) {
  const [picked, setTab] = useState<(typeof TABS)[number]>(only ?? "Employees");
  // Part 18.22: `only` always wins -- Settings pages that reuse this panel used to keep the first page's tab
  const tab = only ?? picked;

  return (
    <Card variant="outlined">
      <CardContent>
        <Typography variant="h6" mb={1}>
          {tr("coreHrPanel.heading")}
        </Typography>
        <Typography variant="body2" color="text.secondary" mb={2}>
          {tr("settings.corehr.intro")}
        </Typography>
        {!only && (<Tabs value={tab} onChange={(_e, value) => setTab(value)} sx={{ mb: 2 }}>
          {TABS.map((t) => (
            <Tab key={t} label={tr(`coreHrPanel.tab.${t}`)} value={t} />
          ))}
        </Tabs>)}
        {tab === "Employees" && <EmployeesTab />}
        {tab === "Org" && <OrgTab />}
      </CardContent>
    </Card>
  );
}
