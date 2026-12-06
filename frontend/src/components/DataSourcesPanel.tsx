import Box from "@mui/material/Box";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

import type { CandidateDataSourceStatus } from "../api/types";
import { tOr, useT } from "../i18n";
import { candidateSourceIcon, candidateSourceIconColor } from "../utils/candidateSourceIcons";
import { timeAgo } from "./candidates/ActivityTimeline";

// Real connection status per channel (see backend/app/reports/router.py
// _candidate_data_sources) -- LinkedIn/Naukri are never shown as connected here, since
// neither has real candidate-import access (separate from the job-posting LinkedIn
// integration built elsewhere in this app, which doesn't grant candidate import).
export default function DataSourcesPanel({ rows }: { rows: CandidateDataSourceStatus[] }) {
  const t = useT();
  return (
    <Stack spacing={2}>
      {rows.map((row) => {
        const Icon = candidateSourceIcon(row.source);
        const color = candidateSourceIconColor(row.source);
        return (
          <Stack key={row.source} direction="row" spacing={1.5} alignItems="center">
            {Icon && (
              <Box
                sx={{
                  width: 36,
                  height: 36,
                  borderRadius: "10px",
                  bgcolor: color ? `${color}1A` : "action.selected",
                  color: color ?? "action.active",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  flexShrink: 0,
                }}
              >
                <Icon fontSize="small" />
              </Box>
            )}
            <Box sx={{ minWidth: 0, flexGrow: 1 }}>
              <Stack direction="row" spacing={0.75} alignItems="baseline" flexWrap="wrap">
                <Typography variant="body2" fontWeight={600} noWrap>
                  {tOr(`candidateSource.${row.source}`, row.label)}
                </Typography>
                <Typography
                  variant="caption"
                  sx={{ color: row.connected ? "success.main" : "error.main", fontWeight: 600 }}
                >
                  {row.connected ? t("dataSources.connected") : t("dataSources.not_connected")}
                </Typography>
              </Stack>
              {/* Only for genuinely connected sources with a real sync timestamp -- never a
                  fabricated time for a source that isn't connected (LinkedIn/Naukri) or
                  hasn't synced anything yet. */}
              {row.connected && (
                <Typography variant="caption" color="text.secondary" display="block">
                  {row.last_sync ? t("dataSources.last_sync", { when: timeAgo(t, row.last_sync) }) : t("dataSources.none_synced")}
                </Typography>
              )}
            </Box>
          </Stack>
        );
      })}
    </Stack>
  );
}
