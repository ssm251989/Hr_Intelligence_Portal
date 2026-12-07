// Part 36.5: the MCP copy-paste setup carries a placeholder (never a real key) and the address the AI client must call.
import { describe, expect, it } from "vitest";

import { mcpSnippets, mcpUrl } from "./McpSection";

describe("MCP setup snippets", () => {
  it("builds every client's setup with a key placeholder and the server address", () => {
    const url = "https://hr.example.com/mcp";
    const s = mcpSnippets(url, "acme");
    for (const text of Object.values(s)) {
      expect(text).toContain("<your API key>");
      expect(text).not.toMatch(/hra_(live|test)_/);
    }
    const desktop = JSON.parse(s.desktop).mcpServers["hr-automation"];
    expect(desktop.command).toBe("npx");
    expect(desktop.args).toContain(url);
    expect(desktop.env.HRA_AUTH).toBe("Bearer <your API key>");
    expect(JSON.parse(s.http).mcpServers["hr-automation"]).toEqual({ type: "http", url, headers: { Authorization: "Bearer <your API key>" } });
    expect(s.code).toBe(`claude mcp add --transport http hr-automation ${url} --header "Authorization: Bearer <your API key>"`);
    const stdio = JSON.parse(s.stdio).mcpServers["hr-automation"];
    expect(stdio.args).toEqual(["-m", "app.mcp"]);
    expect(stdio.env.HRA_COMPANY).toBe("acme");
  });

  it("calls the API's own address", () => {
    expect(mcpUrl("/mcp")).toMatch(/^https?:\/\/[^/]+.*\/mcp$/);
  });
});
