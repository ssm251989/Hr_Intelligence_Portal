// Part 36.5: Settings > Developers > MCP -- the server URL, which key to use, copy-paste config for Claude Desktop and
// other AI clients, the tools with the scope each needs, and the last MCP calls. The snippets carry a placeholder,
// never a real key (a key is shown once, when it is made).
import { useEffect, useState } from "react";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Card from "@mui/material/Card";
import Chip from "@mui/material/Chip";
import Stack from "@mui/material/Stack";
import Tab from "@mui/material/Tab";
import Tabs from "@mui/material/Tabs";
import Typography from "@mui/material/Typography";
import { useTheme } from "@mui/material/styles";
import { http } from "../../api/client";
import { useT } from "../../i18n";
import { formatDateTime } from "../../utils/datetime";

type McpInfo = { path: string; stdio: string; company: string; tools: { name: string; scope: string | null; read_only: boolean }[]; prompts: string[];
  resources: string[]; calls: { at: string | null; tool: string; key: string; status: number; ms: number }[]; docs: string };

const API_BASE: string = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";
const KEY = "<your API key>";

/** The URL an AI client calls: the API's own address (the one-port app serves the API under /_api). */
export function mcpUrl(path: string): string {
  const base = API_BASE.startsWith("/") ? `${window.location.origin}${API_BASE}` : API_BASE;
  return `${base.replace(/\/$/, "")}${path}`;
}

export function mcpSnippets(url: string, company: string): Record<"desktop" | "http" | "code" | "stdio", string> {
  return {
    desktop: JSON.stringify({ mcpServers: { "hr-automation": { command: "npx", args: ["-y", "mcp-remote", url, "--header", "Authorization:${HRA_AUTH}"],
      env: { HRA_AUTH: `Bearer ${KEY}` } } } }, null, 2),
    http: JSON.stringify({ mcpServers: { "hr-automation": { type: "http", url, headers: { Authorization: `Bearer ${KEY}` } } } }, null, 2),
    code: `claude mcp add --transport http hr-automation ${url} --header "Authorization: Bearer ${KEY}"`,
    stdio: JSON.stringify({ mcpServers: { "hr-automation": { command: "<backend folder>\\.venv\\Scripts\\python.exe", args: ["-m", "app.mcp"],
      env: { PYTHONPATH: "<backend folder>", HRA_API_KEY: KEY, HRA_COMPANY: company } } } }, null, 2),
  };
}

export default function McpSection() {
  const t = useT();
  const f = useTheme().palette.fresh;
  const [info, setInfo] = useState<McpInfo | null>(null);
  const [tab, setTab] = useState<"desktop" | "http" | "code" | "stdio">("desktop");
  const [copied, setCopied] = useState<string | null>(null);

  useEffect(() => {
    http.get<McpInfo>("/api/v1/ui/developers/mcp").then(setInfo).catch(() => setInfo(null));
  }, []);
  if (!info) return null;
  const url = mcpUrl(info.path);
  const snippets = mcpSnippets(url, info.company);
  const copy = async (id: string, v: string) => {
    try { await navigator.clipboard.writeText(v); setCopied(id); } catch { /* the text stays selectable */ }
  };
  const code = { fontFamily: "monospace", fontSize: 12.5, whiteSpace: "pre-wrap", wordBreak: "break-all", bgcolor: f.surface2,
    border: `1px solid ${f.line}`, borderRadius: 1, p: 1.25, m: 0 } as const;
  const scopes = Array.from(new Set(info.tools.map((x) => x.scope).filter(Boolean))) as string[];

  return (
    <Card sx={{ p: 2, mt: 2 }} data-testid="mcp-section">
      <Typography variant="h6">{t("dev.mcp.title")}</Typography>
      <Typography variant="body2" sx={{ color: f.muted, mb: 1.5 }}>{t("dev.mcp.intro")}</Typography>

      <Typography variant="subtitle2">{t("dev.mcp.url")}</Typography>
      <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1.5 }}>
        <Box component="code" sx={{ ...code, flex: 1 }}>{url}</Box>
        <Button size="small" onClick={() => copy("url", url)}>{copied === "url" ? t("dev.copied") : t("dev.copy")}</Button>
      </Stack>

      <Typography variant="subtitle2">{t("dev.mcp.which_key")}</Typography>
      <Typography variant="body2" sx={{ color: f.muted, mb: 0.5 }}>{t("dev.mcp.which_key_help")}</Typography>
      <Stack direction="row" spacing={0.5} sx={{ flexWrap: "wrap", gap: 0.5, mb: 1.5 }}>
        {scopes.map((s) => <Chip key={s} size="small" variant="outlined" label={t(`dev.scope.${s}`)} />)}
      </Stack>

      <Typography variant="subtitle2">{t("dev.mcp.config")}</Typography>
      <Tabs value={tab} onChange={(_, v) => setTab(v)} variant="scrollable" sx={{ minHeight: 36 }}>
        <Tab value="desktop" label={t("dev.mcp.tab_desktop")} sx={{ minHeight: 36 }} />
        <Tab value="http" label={t("dev.mcp.tab_http")} sx={{ minHeight: 36 }} />
        <Tab value="code" label={t("dev.mcp.tab_code")} sx={{ minHeight: 36 }} />
        <Tab value="stdio" label={t("dev.mcp.tab_stdio")} sx={{ minHeight: 36 }} />
      </Tabs>
      <Typography variant="caption" sx={{ color: f.muted, display: "block", my: 0.75 }}>{t(`dev.mcp.help_${tab}`)}</Typography>
      <Box component="pre" sx={code}>{snippets[tab]}</Box>
      <Stack direction="row" spacing={1} sx={{ mt: 0.75, mb: 1.5 }}>
        <Button size="small" onClick={() => copy(tab, snippets[tab])}>{copied === tab ? t("dev.copied") : t("dev.copy")}</Button>
        <Typography variant="caption" sx={{ color: f.muted, alignSelf: "center" }}>{t("dev.mcp.replace_key")}</Typography>
      </Stack>

      <Typography variant="subtitle2">{t("dev.mcp.tools")}</Typography>
      <Stack direction="row" spacing={0.5} sx={{ flexWrap: "wrap", gap: 0.5, mb: 0.5 }}>
        {info.tools.map((x) => (
          <Chip key={x.name} size="small" color={x.read_only ? "default" : "primary"} variant="outlined" sx={{ fontFamily: "monospace" }}
            label={`${x.name}${x.scope ? ` · ${t(`dev.scope.${x.scope}`)}` : ""}`} />
        ))}
      </Stack>
      <Typography variant="caption" sx={{ color: f.muted, display: "block", mb: 1.5 }}>{t("dev.mcp.safety")}</Typography>

      <Typography variant="subtitle2">{t("dev.mcp.calls")}</Typography>
      {info.calls.length === 0 ? <Typography variant="body2" sx={{ color: f.muted }}>{t("dev.mcp.no_calls")}</Typography> : (
        <Box component="table" sx={{ width: "100%", borderCollapse: "collapse", "& td, & th": { py: 0.5, pr: 1, borderBottom: `1px solid ${f.line}`, textAlign: "left", fontSize: 13 } }}>
          <thead><tr><th>{t("dev.mcp.col_time")}</th><th>{t("dev.mcp.col_tool")}</th><th>{t("dev.mcp.col_key")}</th><th>{t("dev.mcp.col_result")}</th></tr></thead>
          <tbody>
            {info.calls.map((c, i) => (
              <tr key={i}>
                <td>{c.at ? formatDateTime(c.at) : ""}</td>
                <td style={{ fontFamily: "monospace" }}>{c.tool}</td>
                <td>{c.key}</td>
                <td>{c.status < 400 ? t("dev.mcp.ok", { ms: c.ms }) : t("dev.mcp.refused", { status: c.status })}</td>
              </tr>
            ))}
          </tbody>
        </Box>
      )}
      <Typography variant="caption" sx={{ color: f.muted, display: "block", mt: 1 }}>{t("dev.mcp.docs", { path: info.docs })}</Typography>
    </Card>
  );
}
