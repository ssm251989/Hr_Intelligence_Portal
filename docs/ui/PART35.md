# PART 35 - Settings, permissions and server messages in Hindi and Tamil - proof (2026-12-06)

Proof on the **sandbox company** (`sandbox.localhost`), API :8010 (`TENANCY_MODE=multi`, `DEV_MAIL_CAPTURE` -> Mailpit),
web :5174, signed in with the e2e sign-ins (`frontend/e2e/tools/seed_roles.py`). No mail left the PC.

## What was done

| Block | What | Where |
|---|---|---|
| 35.1 | Every setting in `help_catalog.py` gets `help_i18n_key` / `affects_i18n_key` / `group_i18n_key`; the API still sends the English as the fallback | `backend/app/platform/settings/help_catalog.py`, `settings/router.py` |
| 35.2 | English bundle **generated** from `help_catalog.py` (212 settings + 212 "Changes:" lines + 47 group names); Hindi and Tamil for all of them, then a second reviewer pass on every line | `backend/scripts/gen_setting_i18n.py` (`--check` fails when the two drift), `frontend/src/i18n/pages/settingHelp*.ts` |
| 35.3 | Settings panels show the translated name, description and "Changes:" line; a key with no text shows the server's English, never a name made from the key | `PlatformSettingsPanel.tsx` (`settingName`, `settingAffects`), `SettingsCategoryPage.tsx` |
| 35.4 | "(revert to vN)" shown as "(went back to vN)" / Hindi / Tamil (stored value stays English); history date in the company format and the person's language (month names in Hindi / Tamil); group names; search keywords in Hindi and Tamil ("लोगो", "லோகோ" find Branding) | `PlatformSettingsPanel.tsx`, `utils/datetime.ts` (`dateLocale`), `settingsKeywords.ts` |
| 35.4b | All 226 permissions get a friendly name in EN / HI / TA (`permission.<code>`, EN generated from the permission registry by the same script); the code stays as small grey text; role names translated (custom roles stay as typed) | `iam/permissions.py`, `iam/api_router.py`, `permissionNames*.ts`, `AccessControlPanel.tsx`, `i18n/roleNames.ts` |
| 35.4 (rest) | The rest of the English on Hindi / Tamil pages from the Part 34 click report: filter labels, status words, month names, and the text the server sends (health checks, setup steps, system health, inbox titles, recent activity, shortlisting insights, audit actions, Autopilot lines, screening remarks, stage names) | server keeps its English and also sends a key + values (`i18n`/`vars`, `detail_key`, `title_i18n`, `details.i18n`, `insights_i18n`, activity `action`/`subject`); `i18n/serverText.ts`, `i18n/stageNames.ts`, `pages/serverText.ts`, `auditActions.ts`, `autopilotSummaries.ts`, `part35*.ts` |

Also fixed: a Hindi / Tamil line with no separate singular lost to the English `_one` line when the count was 1
("1 approval waiting" in English on a Hindi page). `t()` now takes the `_one` line only from the person's own language.

## Checks (35.5)

- `npm run i18n:check`: 0 missing; it now also fails when an English key has no Hindi or Tamil line.
- `backend/tests/test_setting_i18n.py`: the generated bundle matches `help_catalog.py` and the permission registry;
  every registered setting is in the catalog; Hindi and Tamil have exactly the English keys; permission names are plain words.
- `frontend/src/i18n/part35.test.ts`: setting names, history marker, permission and role names, server text with
  values, plurals, screening remarks, activity lines, audit actions, month names; anything without a key shows the
  server's English.

### Language crawl (Part 34 `e2e/language.spec.ts`, 5 roles x Hindi + Tamil, every page in each menu)

| | Pages crawled | Pages with any English word | English words in all | Errors |
|---|---|---|---|---|
| Part 34 report (before) - every page | 348 | 234 | 3902 | 0 |
| Part 35 final crawl - every page | 348 | 174 | 1246 | 0 |
| Part 34 report (before) - Settings pages | 108 | 106 | 1968 | 0 |
| Part 35 final crawl - Settings pages | 146 | 69 | 414 | 0 |

(The crawl now opens 146 Settings pages instead of 108: the Part 34 fixes let it reach more of them. Results in
`frontend/e2e/results/pages.jsonl`, `area` = `language-hi` / `language-ta`; 12 tests passed in 20.3 min.)

After that crawl four more gaps were fixed (bundle text only, covered by `part35.test.ts` / i18n-check): the
Shortlist page kept "Match score" / "Shortlist threshold" in English inside Hindi and Tamil sentences; Settings > Modules
named modules and the Settings path in English; Employee rules said "हर कर्मचारी को Employee मिलता है"; the job
experience chip read "2-7 yrs" (now "2-7 वर्ष" / "2-7 ஆண்டுகள்").

What is still English, and why it stays:

- **Data** - names (sandbox people, the "E2E ..." sign-ins), job titles, cities, skills, pool names, email subjects
  and template text written by the company, sample file names, master-list values, API key names, rows Autopilot
  stored before this part.
- **Product names and codes** - Claude model ids, Bedrock region values, Monster / Shine / Resdex, Zoho, Leegality,
  Jitsi, OpenStreetMap, webhook event codes, `X-Signature`, `Retry-After`, setting values (`none`, `full`, `manager`),
  stage codes shown as grey captions, email header names (From / Reply-To / BCC).

On the Settings pages every word left falls in one of those two groups: the E2E sign-in names on Users / Two-step,
stage codes under each stage name (and the hiring pages that open Stages when their module is off), the setting key
caption "recruitment.negotiation.busy_source = \"internal\"", the email-template text and subjects the company wrote,
the communication log, sample policy files, master lists (Asset Category), job-board product names, Claude model ids,
Bedrock region values, the example address "Asha Verma -> asha.verma@yourcompany.com" (the made-up name Part 34.3
chose), and example values typed into hints ("English, Hindi, Tamil", "Enter" as the key name).

## Screenshots (`docs/ui/part35/`)

| | Hindi | Tamil |
|---|---|---|
| All settings - name, description, "Changes:" line, group names | ![](part35/hi-settings-all.png) | ![](part35/ta-settings-all.png) |
| A setting's history - "went back to", date in the person's language | ![](part35/hi-setting-history.png) | ![](part35/ta-setting-history.png) |
| Roles > Edit permissions - friendly names, code in grey | ![](part35/hi-permissions.png) | ![](part35/ta-permissions.png) |
| Search "लोगो" / "லோகோ" finds Branding | ![](part35/hi-search-logo.png) | ![](part35/ta-search-logo.png) |
| System health - server text | ![](part35/hi-system-health.png) | ![](part35/ta-system-health.png) |
| Hiring stages | ![](part35/hi-stages.png) | ![](part35/ta-stages.png) |
| Audit log - actions | ![](part35/hi-audit.png) | ![](part35/ta-audit.png) |
| Home | ![](part35/hi-home.png) | ![](part35/ta-home.png) |
| Autopilot | ![](part35/hi-autopilot.png) | ![](part35/ta-autopilot.png) |
| Candidates - filters, status words, dates | ![](part35/hi-candidates.png) | ![](part35/ta-candidates.png) |

Rebuild: `cd frontend && npx playwright test e2e/part35-shots.spec.ts` (needs the sandbox sign-ins, see `e2e/README.md`).

## Lines worth a native speaker's read

The translators and reviewers flagged these as their best choice, not a certain one:

- Employee status `absconded`: "बिना बताए गायब" / "சொல்லாமல் விலகினார்"; separation `death`: "निधन" / "மறைவு".
- Screening `knocked_out`: "a must-have condition was not met".
- Hindi pass / fail words "पास" / "फ़ेल"; Tamil short "ago" forms ("நிமி. முன்", "மணி. முன்").
- "Career Portal" = வேலைவாய்ப்பு இணையதளம்; the import folders "Ready to Upload" / "Already Uploaded" are translated
  as ideas - if they are real folder names on the server they should go back to English.
- Some audit actions had no clear source in the code and got generic words: `approve`, `ignore`, `restart`,
  `auto_shortlist_release_result` ("Automatic shortlisting result shared").
- Some status chips now read friendlier than the code in English too: `pre_hire` "Not joined yet", `no_show` "Did not join".

## Tests

- Backend, 12 batches of 10 files: **1800 passed, 0 failed** (baseline 1796 + 4 in `test_setting_i18n.py`). The
  one failure in the first run was `test_no_hardcoded_tenant_values`: the tracker-path placeholder moved from
  `InterviewTrackerSettingsCard.tsx` into the bundle, so its `hardcode_allowlist.txt` entry moved with it; passes now.
- Frontend: vitest **25 files, 97 tests passed**; `npm run i18n:check` 0 missing (5681 keys); `tsc -b` clean;
  `npm run build` OK.
- `python -m scripts.gen_setting_i18n --check`: generated bundles match the backend.
