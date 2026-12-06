import AddCircleOutlineIcon from "@mui/icons-material/AddCircleOutline";
import UploadFileOutlinedIcon from "@mui/icons-material/UploadFileOutlined";
import ContentCopyOutlinedIcon from "@mui/icons-material/ContentCopyOutlined";
import ArchiveOutlinedIcon from "@mui/icons-material/ArchiveOutlined";
import Button from "@mui/material/Button";
import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import Tooltip from "@mui/material/Tooltip";

import { useT } from "../i18n";

const COMING_SOON_ACTIONS = [
  { labelKey: "quickActions.bulk_import", icon: UploadFileOutlinedIcon },
  { labelKey: "quickActions.duplicate", icon: ContentCopyOutlinedIcon },
  { labelKey: "quickActions.archive", icon: ArchiveOutlinedIcon },
];

export default function QuickActionsPanel({ onCreateJob }: { onCreateJob: () => void }) {
  const t = useT();
  return (
    <Stack spacing={1.5}>
      <Button variant="contained" startIcon={<AddCircleOutlineIcon />} onClick={onCreateJob} fullWidth>
        {t("quickActions.create_job")}
      </Button>
      {COMING_SOON_ACTIONS.map(({ labelKey, icon: Icon }) => (
        <Tooltip key={labelKey} title={t("quickActions.coming_soon")} placement="right">
          <span>
            <Button variant="outlined" startIcon={<Icon />} disabled fullWidth>
              {t(labelKey)}
              <Chip label={t("quickActions.soon")} size="small" sx={{ ml: 1 }} />
            </Button>
          </span>
        </Tooltip>
      ))}
    </Stack>
  );
}
