import { useEffect, useState } from "react";
import Alert from "@mui/material/Alert";
import CircularProgress from "@mui/material/CircularProgress";
import List from "@mui/material/List";
import ListItem from "@mui/material/ListItem";
import ListItemText from "@mui/material/ListItemText";
import Typography from "@mui/material/Typography";

import { extractErrorMessage, reportsApi } from "../api/client";
import type { RecentActivityItem } from "../api/types";
import { t as tr, useT } from "../i18n";
import { activityText } from "../i18n/serverText";

function timeAgo(isoTimestamp: string): string {
  const seconds = Math.max(0, (Date.now() - new Date(isoTimestamp).getTime()) / 1000);
  if (seconds < 60) return tr("activityFeed.just_now");
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return tr("activityFeed.minutes_ago", { n: minutes });
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return tr("activityFeed.hours_ago", { n: hours });
  const days = Math.floor(hours / 24);
  return tr("activityFeed.days_ago", { n: days });
}

export default function RecentActivityFeed({
  limit = 10,
  refreshSignal = 0,
  dense = false,
}: {
  limit?: number;
  refreshSignal?: number;
  dense?: boolean;
}) {
  const [items, setItems] = useState<RecentActivityItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const t = useT();

  useEffect(() => {
    setLoading(true);
    setError(null);
    reportsApi
      .recentActivity(limit)
      .then((res) => setItems(res.items))
      .catch((err) => setError(extractErrorMessage(err, t("activityFeed.load_failed"))))
      .finally(() => setLoading(false));
  }, [limit, refreshSignal]);

  if (loading) {
    return <CircularProgress size={20} />;
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  if (items.length === 0) {
    return (
      <Typography color="text.secondary" variant="body2">
        {t("activityFeed.empty")}
      </Typography>
    );
  }

  return (
    <List dense={dense} disablePadding>
      {items.map((item) => (
        <ListItem key={item.id} disableGutters divider>
          <ListItemText
            primary={activityText(item)}
            secondary={timeAgo(item.created_at)}
            slotProps={{ primary: { variant: "body2" }, secondary: { variant: "caption" } }}
          />
        </ListItem>
      ))}
    </List>
  );
}
