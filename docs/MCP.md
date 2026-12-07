# HR Automation MCP server

Let your own AI assistant (Claude, ChatGPT, Copilot, Cursor, an agent you wrote ...) look things up in HR Automation
and start work there through the [Model Context Protocol](https://modelcontextprotocol.io). The MCP server is a
second door to the same code as the screens and the [public API](PUBLIC_API.md): the same keys, scopes, permissions,
approval cards, rate limit and audit log. Nothing is decided about a person without a human.

- Server URL (Streamable HTTP): `https://<your-company-host>/mcp` (the one-port Windows app: `http://<host>:<port>/mcp`,
  also `/_api/mcp`)
- On the server machine (stdio): `python -m app.mcp`, run from the `backend` folder
- Settings > Developers > **MCP** shows the URL, copy-paste setup for each client and the last calls.

## 1. Make a key

An admin opens **Settings > Developers**, creates a key and ticks the scopes the assistant needs (table below). The
key is shown once. Give each assistant its own key: you see its calls on its own and can revoke it on its own.

A key **acts as the person who created it**: their permissions, their company only. Test keys (`hra_test_`) work only
on a sandbox company; its mail goes to Mailpit.

Without the **sensitive** scope, personal data is masked in every answer: an email becomes `a***@example.com`, a
phone number keeps its last 4 digits, pay (salary, CTC, salary band) is replaced by "(hidden - needs the 'sensitive'
scope)". Names, ids, statuses and scores stay.

## 2. Connect a client

Replace `<your API key>` with the key.

**Claude Desktop** (Settings > Developer > Edit config, `claude_desktop_config.json`; needs Node.js for the bridge):

```json
{
  "mcpServers": {
    "hr-automation": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://<your-company-host>/mcp", "--header", "Authorization:${HRA_AUTH}"],
      "env": { "HRA_AUTH": "Bearer <your API key>" }
    }
  }
}
```

**Clients that speak Streamable HTTP with headers** (Cursor, VS Code, many agent frameworks):

```json
{ "mcpServers": { "hr-automation": { "type": "http", "url": "https://<your-company-host>/mcp",
  "headers": { "Authorization": "Bearer <your API key>" } } } }
```

**Claude Code**:

```bash
claude mcp add --transport http hr-automation https://<your-company-host>/mcp --header "Authorization: Bearer <your API key>"
```

**On the server machine (stdio)** - the client starts the server itself:

```json
{ "mcpServers": { "hr-automation": { "command": "<backend folder>\\.venv\\Scripts\\python.exe", "args": ["-m", "app.mcp"],
  "env": { "PYTHONPATH": "<backend folder>", "HRA_API_KEY": "<your API key>", "HRA_COMPANY": "<company slug>" } } } }
```

`HRA_COMPANY` is not needed on an install with one company. The key is checked before the server starts.

**MCP Inspector** (to try it out): `npx @modelcontextprotocol/inspector`, add a server with *Streamable HTTP* and the
URL, then open the server's **Settings > Custom Headers** and add `Authorization` = `Bearer <your API key>` (importing
a client config keeps the URL but not the headers). Command line: `npx @modelcontextprotocol/inspector --cli <URL>
--transport http --header "Authorization: Bearer <your API key>" --method tools/list`.

## 3. Tools

Every tool calls the same function as the screen or the public API. Answers start with a `summary` in plain words,
followed by the ids and figures.

| Tool | What it does | Scope | Same as |
|---|---|---|---|
| `search_candidates` | Find applications by candidate name or email, optionally one job / status | candidates | Candidates list |
| `get_application` | Status, score, next step, the card waiting for HR | candidates | `GET /applications/{id}` |
| `get_journey` | What the agents did for an application | candidates | `GET /applications/{id}/journey` |
| `list_jobs`, `get_job` | Jobs; one job with its JD (band only with *sensitive*) | jobs | `GET /jobs`, `GET /jobs/{id}` |
| `list_waiting_cards` | Approval cards waiting for the key's owner | cards | `GET /cards` |
| `hiring_funnel_summary` | Applied → screened → shortlisted → interviewed → offered → joined, per period / job | candidates | Home > Hiring funnel |
| `who_joins` | Who joins between two dates, role and readiness | onboarding | Onboarding board |
| `policy_answer` | Passages from the HR handbook that answer a question, with document and section | policies | the AI assistant's handbook search |
| `screen_resume` | Resume text + job or JD → score, reasons, missing skills (nothing stored) | screening | `POST /screenings` |
| `draft_jd` | Draft a JD from role inputs (nothing saved) | jobs | `POST /jd-drafts` |
| `create_job` | Create a job as a **draft**; the Job agent prepares a Publish card - never published | jobs | `POST /jobs` |
| `add_application` | Apply for a candidate (resume as base64, consent required) | candidates | `POST /jobs/{id}/applications` |
| `send_interview_times` | Send interview times now (the candidate gets an email) | scheduling | `POST /applications/{id}/interview-scheduling` |
| `decide_card` | Approve / edit / reject a card the key's owner may decide - needs `confirm=true` | cards | `POST /cards/{id}/decision` |

Tools also check the permission of the screen they mirror (e.g. `hiring_funnel_summary` needs
`recruitment.pipeline.view`, `who_joins` needs `onboarding.preboarding.view`).

### decide_card needs confirm

Call it first **without** `confirm`: nothing changes, and the answer says what would happen (`confirm_needed: true`,
the card and what would be applied). Show that to the person, and only after they agree call it again with
`confirm=true`. Cards the key's owner may not decide are refused, even for the preview.

## 4. Resources and prompts

| Resource | Content |
|---|---|
| `hra://jobs` | The jobs, each with a link to its JD |
| `hra://jobs/{job_id}` | One job's description |
| `hra://policies` | The policy documents the key's owner may read, with their sections |
| `hra://policies/{document_id}` | One policy document, section by section |

Prompts: **screen_these_resumes** (job), **what_is_waiting_for_me**, **hiring_status_of_job** (job).

## 5. Safety, limits, errors

- No tool deletes anything. Decisions about a person happen only through `decide_card` with `confirm=true`. Creating
  a job never publishes it.
- Every call is written to the audit log (`mcp_<tool>`, actor `mcp:<key name>`, the key's prefix and who it acts as;
  resume text and questions are logged only as their length) and metered with the public API's calls (`api_usage`,
  method `MCP`).
- Rate limit: one budget per key for the public API and MCP together (Settings: `platform.api.rate_limit_per_minute`).
- A wrong, missing, revoked or expired key gets HTTP 401 before any MCP message, in the public API's error shape. A
  refused call comes back as a tool error whose text starts with a code: `missing_scope`, `module_not_active`,
  `forbidden`, `not_found`, `conflict`, `invalid`, `rate_limited`, `ai_unavailable`, `server_error`.
- The server is stateless (no MCP session id): each request carries the key, so a revoked key stops at once.
