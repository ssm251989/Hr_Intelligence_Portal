# PART 36 - MCP server: other AI tools use the HR agents - proof (2026-12-07)

Proof on the **sandbox company** (`ctd-techs-sandbox`, host `sandbox.localhost`), API :8010 (`TENANCY_MODE=multi`,
`DEV_MAIL_CAPTURE` -> Mailpit). The key is a test key, "MCP proof (Part 36)". It was made by the sandbox admin with the
scopes screening, jobs, candidates, scheduling, cards, onboarding and policies. It does **not** have **sensitive**, so
personal data is masked in every answer below. No mail left the PC, and no tool was called with `confirm=true` on live
data.

## What was done

| Block | What | Where |
|---|---|---|
| 36.1 | MCP server on the official `mcp` SDK (2.3). Served over Streamable HTTP at `/mcp` on the same app: `main.py` (also `/_api/mcp`) and the one-port `web.py`. Stateless: one session manager per request, so tools run in the request's own context and a revoked key stops at once. stdio entry: `python -m app.mcp` (`HRA_API_KEY`, `HRA_COMPANY`); the key is checked before the server starts. Auth = Part 30 API keys (Bearer). A wrong, missing or revoked key gets HTTP 401 in the public API's error shape before any MCP message. One rate-limit budget per key for the public API and MCP together; every call is metered in `api_usage` (method `MCP`, endpoint `mcp/<tool>`). | `backend/app/mcp/{http,context,__main__}.py`, `public_api/base.py` (`authenticate_key`, `check_caller` shared with the public API), `platform/ops/rate_limit.py`, `main.py`, `web.py` |
| 36.2 | 15 tools, each calling the same function as the screen or public API. Read tools: `search_candidates` (Candidates list), `get_application`, `get_journey`, `list_jobs`, `get_job`, `list_waiting_cards`, `hiring_funnel_summary` (Home funnel), `who_joins` (Onboarding board, date range), `policy_answer` (the AI assistant's handbook search, with document + section). Act tools: `screen_resume`, `draft_jd`, `create_job` (draft only; the Job agent's Publish card), `add_application`, `send_interview_times`, `decide_card`. Each tool needs its public-API scope, plus the permission of the screen it mirrors. Every answer starts with a `summary` in plain words, then ids. Masking without **sensitive**: email `a***@domain`, phone keeps its last 4 digits, pay hidden. New scopes: `onboarding`, `policies`. | `backend/app/mcp/server.py`, `mcp/masking.py`, `models/public_api.py` |
| 36.3 | Resources: `hra://jobs`, `hra://jobs/{job_id}` (JD), `hra://policies`, `hra://policies/{document_id}` (sections; only documents the key's owner may read). Prompts: `screen_these_resumes`, `what_is_waiting_for_me`, `hiring_status_of_job`. | `server.py` |
| 36.4 | Safety: no tool deletes anything. `decide_card` refuses cards the owner may not decide (even for the preview). Without `confirm=true` it changes nothing and returns what would happen. Every call is written to the audit log (`mcp_<tool>`, actor `mcp:<key name>`, key prefix, who it acts as); resume text and questions are logged only as their length. Tool annotations: read-only / not destructive. Each description says plainly what the tool does and ends with "Scope: X". | `mcp/context.py` (`tool_call`), `server.py` |
| 36.5 | Settings > Developers > **MCP** section: the server address with a copy button, which key and scopes to use, copy-paste setup for Claude Desktop (`mcp-remote`), other HTTP clients, Claude Code and stdio (always the placeholder `<your API key>`, never a real key), the tools with their scope, the safety note, the last 20 MCP calls (time, tool, key, result), and the guide `docs/MCP.md`. Admin only. EN / HI / TA. | `public_api/developers_router.py` (`GET /api/v1/ui/developers/mcp`), `pages/developers/McpSection.tsx`, `i18n/pages/developers.ts`, `docs/MCP.md` |

Found by the proof and fixed: screening reasons showed the matcher's code "strong_fit" to people (public API and MCP).
They now say "Strong fit" / "Possible fit" / "Weak fit" (`public_api/router.py` `FIT_WORDS`, test added).

## Tests (36.6)

`backend/tests/test_mcp.py` (30 tests) goes through `/mcp` with real JSON-RPC. It covers:

- **auth**: no key, wrong key or revoked key gets 401 before any MCP message;
- **scope** per tool;
- **module** not active;
- **rate limit** shared with the public API, and **metering**;
- **audit** row with the key name;
- **other company**: a key does not work in another company;
- **same result as the screen** for applications, journey, jobs, cards, funnel (`/api/v1/home/funnel`), screening, JD draft, interview times and card decisions;
- **masking**, and `sensitive` for the salary band;
- **permission** of the mirrored screen;
- `create_job` stays a draft;
- `decide_card` reviewer rules, and **confirm needed**;
- resources, prompts, stdio, the `web.py` routes, and the Developers endpoint (admin only).

`frontend/src/pages/developers/McpSection.test.ts` checks that every setup snippet carries the placeholder and the
server address, never a key.

Results are in "Checks" below.

## Proof (36.6)

### 1. MCP Inspector (v2.13), Streamable HTTP, against the sandbox

The server was imported into the Inspector from the "Other AI clients" JSON on the Developers page. The Inspector's
import kept the address but dropped the headers, so `Authorization` and `X-Tenant-Slug` were entered under Settings >
Custom Headers. Connected: the Inspector shows the server's own name "HR Automation" and lists 15 tools, 3 prompts and
the resources.

![connected](part36/inspector_1_connected.png)

**"Who is waiting for an interview decision?"**: `list_waiting_cards` returns the 3 cards waiting for the sandbox admin,
with the emails masked:

![waiting cards](part36/inspector_2_waiting_cards.png)

**"Screen this resume for job Sandbox Backend Developer"**: `screen_resume` with a made-up resume and the job's id
gives "Score 90/100. Strong fit". Nothing is stored.

![screen form](part36/inspector_3_screen_form.png)
![screen result](part36/inspector_4_screen_result.png)

**Confirm needed**: `decide_card` with "approve" and *Confirm* unticked changes nothing. It answers "Nothing changed
yet ..." with `confirm_needed: true`, the card, and what would be applied:

![decide preview](part36/inspector_5_decide_preview.png)

The Inspector CLI (`npx @modelcontextprotocol/inspector --cli ... --transport http`) gave the same answers.

### 2. A real Claude model with this MCP server as its tools (replaces the Claude Desktop step)

The owner chose this on 2026-12-07: Claude Desktop is installed but cannot be driven from the command line. A small
script connects an MCP client to `/mcp` with the proof key and hands the 15 tools to **Claude Opus 5.5**
(`claude-opus-5-5`) through the sandbox company's **own Anthropic connection** (the app's `_real_client`;
`ai.provider` stays `anthropic`). Claude chose the tools itself. Full transcript:
[part36/claude_api_transcript.md](part36/claude_api_transcript.md).

**"Who is waiting for an interview decision?"**

Claude called `list_waiting_cards`, then `search_candidates` (status interviewed, then everyone), then `get_application`.
Its answer: **nobody is waiting for an interview decision**.

- The 3 waiting cards only ask to link interviewers to employees.
- No candidate has the status "interviewed".
- The closest case is Kiran Das (Sandbox Backend Developer): HR selected Kiran, interview times are being arranged, and
  no card is waiting.

Claude offered to send interview times. It did not send them.

This is the true state of the sandbox. Shared-RLS companies cannot schedule interviews yet (the known singleton-table
gap, deferred by the owner), so no interview has happened and none was faked for the proof.

**"Screen this resume for job Sandbox Backend Developer"** (made-up resume)

Claude called `list_jobs` to find the job's id, then `screen_resume`. Result: **88/100, strong fit**, skills match 100%,
location 100 (Chennai), no failed knock-out questions. Claude said nothing was saved, and that adding an application
would need the resume file, the email and the candidate's consent.

Scores differ a little between runs (88 here, 90 in the Inspector), as they do on the screen: the AI matcher scores
each time.

Claude also noticed that Kiran's score is 98 in `get_application` but 95 in `search_candidates`. These are two
different fields, each the same as its screen: the application's composite score (public API, Part 30) and the
Candidates list's match score. They were left as they are.

### 3. Settings > Developers > MCP

The "Last calls" table shows the calls above (Claude run 9:39, Inspector 10:12-10:17), all by the key
"MCP proof (Part 36)":

![developers MCP](part36/developers_mcp_en.png)

Hindi and Tamil (the person's saved language, set back to English afterwards):

![developers MCP hi](part36/developers_mcp_hi.png)
![developers MCP ta](part36/developers_mcp_ta.png)

## Checks

- Backend, run in batches of 10 files: **1830 passed**, 0 failed (1800 before Part 36 + 30 in `test_mcp.py`).
- Frontend: vitest **99 passed** (26 files); `npm run i18n:check` OK (5703 keys, 0 missing in Hindi and Tamil);
  `tsc --noEmit` clean; `npm run build` OK.
