# PART 37 - Many companies on one app, each with its own database - proof (2026-12-07)

Proof on this PC: one API process on :8010 (`uvicorn app.web:app`, `TENANCY_MODE=multi`, the built web app on the
same port, the API under `/_api`) and Mailpit (`DEV_MAIL_CAPTURE`), so no mail left the PC. There were four
companies:

| Company | Isolation | Database | Host |
|---|---|---|---|
| CTD Techs (`ctd-techs`, tenant #1) | dedicated (installation DB) | `hr_automation` | `ctd-techs.localhost:8010` |
| Sandbox (`ctd-techs-sandbox`) | shared_rls | `hr_automation` (RLS) | `ctd-techs-sandbox.localhost:8010` |
| Kaveri Foods (made-up) | dedicated_db | `hrms_t_kaveri_foods` | `kaveri-foods.localhost:8010` |
| Asha Textiles (made-up) | dedicated_db | `hrms_t_asha_textiles` | `asha-textiles.localhost:8010` |

Kaveri Foods and Asha Textiles were made by the real public sign-up: confirm email, then provisioning, which creates
the company's own database, runs the migrations and sets the defaults. They wait for CTD's approval (requests
ACT-2026-00222 and ACT-2026-00223). **Owner decision (2026-12-07): do not approve them.** So their live proof is:
sign-in on their own host, the waiting page, every gated page refused, and the agents skipping them. Scheduling, mail
and agents run live on ctd-techs and the sandbox. The two approved dedicated-database paths (sign-in, data, CTD code
entered, gated page opens, scheduling) are proven by tests that make real dedicated databases (below).

A backup was taken before any migration (`python -m hrctl.backup run`, `backups/hrms-*-20261207-1314`).

## What was done

| Block | What | Where |
|---|---|---|
| 37.1 | Interview scheduling settings, the HR mailbox and local import hold **one row per company** (unique `tenant_id`, RLS). The migration gives the old installation row (`id = 1`) to ctd-techs. `company_row()` reads the current company's row and makes it the first time. Reading the mailbox settings never creates a row. The mailbox password stays encrypted under `MASTER_KEY`. The local import scan and the HR inbox poll loop over every company, each on its own interval. New companies get the three rows at provisioning. Test keys can now schedule interviews (docs/PUBLIC_API.md). | `alembic/versions/f37a1c2d3e4b_*`, `platform/tenancy/company_row.py`, `interview_scheduling/storage.py`, `integrations/hr_email.py`, `local_import/{storage,scheduler}.py`, `hr_inbox/router.py` |
| 37.2 | **A database per company.** The host name (`<slug>.<TENANT_HOST_SUFFIXES>`, then a `TenantDomain`, then `X-Tenant-Slug`) picks the company through the control plane. Each ORM session takes its engine from the company in context (`TenantRoutingSession`). Each dedicated company gets one small pool (`TENANT_DB_POOL_SIZE=3` + `MAX_OVERFLOW=2`). Pools idle for `TENANT_DB_IDLE_CLOSE_SECONDS` are closed by a 5-minute job; at most `TENANT_DB_MAX_ENGINES`, least recently used closed first. A company still being set up gets 503. `hrctl migrate` reaches every company database. Scheduler jobs, Autopilot, webhooks and agents run per company in its own database. `hrctl backup` also dumps each company database. | `platform/tenancy/{engines,middleware,provisioning}.py`, `core/database.py`, `core/config.py`, `hrctl/backup.py` |
| 37.3 | **Sign-up makes a dedicated-database company end to end**: confirm email, then its own database, then admin sign-in on its own host. CTD approval still gates every module until the signed code is entered. | `platform/tenancy/signup.py`, `tests/test_signup.py` |
| 37.4 | **Files per company**: `<store>/<tenant_id>/<kind>/<name>` for every writer (resumes, photos, BGV, vendor reports, exports, joining documents, onboarding, offers, payslips, policies, media, exit, imports). One store, one setting: a local folder by default, or an S3-compatible bucket with `FILE_STORAGE=s3`. Files from before Part 37 are still found. `python -m hrctl.files move-to-companies --apply` moved them on this PC (ctd-techs 10 files, sandbox 1); 193 files that no row refers to were left where they were. | `platform/files/store.py`, `hrctl/files.py`, all writers |
| 37.5 | Found by the live proof and fixed. (1) Behind the one-port app's `/_api` mount, the tenant-less sign-up path, the module and licence gates, rate limits, idempotency and the agency check read the mounted path, so they were silently skipped. They now read the API's own path (`core/paths.app_path`). (2) Interview emails existed for tenant #1 only, so the sandbox could not send interview times ("No published email/en template"). Every company now gets the built-in templates at provisioning, or the first time it needs one. A company's own template is never replaced. | `core/paths.py`, `platform/comms/builtin_templates.py`, `platform/comms/templates.py` |

## Live proof

### Each company signs in on its own host and sees only its own data

| | Screenshot |
|---|---|
| Kaveri Foods' admin signed in with email + password at `kaveri-foods.localhost:8010` (its own database): the CTD waiting page | ![](part37/01_kaveri_signed_in_waits_for_ctd.png) |
| Asha Textiles on its own host: its own name, its own request number | ![](part37/02_asha_own_host_waits_for_ctd.png) |
| Kaveri Foods' candidates: refused until CTD approves (`WAITING_FOR_CTD` 403) | ![](part37/03_kaveri_candidates_gated.png) |
| The sandbox at `ctd-techs-sandbox.localhost:8010` | ![](part37/04_sandbox_home.png) |
| The sandbox's candidates: only its own (Kiran Das) | ![](part37/05_sandbox_only_its_candidates.png) |
| CTD Techs' candidates, filtered to the proof candidates (the full list holds real people and is not shown here) | ![](part37/06_ctd_techs_only_its_candidates.png) |

The ctd-techs and sandbox screenshots were signed in with a short-lived admin token placed in the browser. This proof
never types or handles those companies' passwords.

### Each company schedules an interview, and the mail comes from its own mailbox

- **Sandbox**: a **test key** (`hra_test_…`, scopes incl. scheduling) called the public API's "send interview times
  now" for Kiran Das. The answer was `200 {"outcome": "started"}`. Its first try failed with the missing-template error,
  which led to fix 37.5 (2). The mail went from **the sandbox's own HR mailbox** `hr@ctd-techs-sandbox.example` to
  its interviewer.
- **CTD Techs**: the Interviews screen's "send now" for the made-up "Proof Candidate P37 (made-up)". The mail went
  from ctd-techs' own mailbox to its interviewer.

![](part37/07_mailpit_interview_mail_each_company_mailbox.png)

Sign-up mails: each company's confirmation, then CTD's first-access requests ACT-2026-00222 / -00223, sent from the
platform mailbox:

![](part37/08_mailpit_signup_and_ctd_requests.png)

### Agents run for every company, each in its own database

The in-app scheduler runs every job for every active company. From `jobs.status` (control plane):

```
autopilot_events  {'ctd-techs': {'events': 0, 'handled': 0, 'job_cards': 0},
                   'ctd-techs-sandbox': {'events': 0, 'handled': 0, 'job_cards': 0},
                   'kaveri-foods': {'skipped': 'waiting for CTD approval'}, 'asha-textiles': {...}}
public_webhooks   {'ctd-techs': {'queued': 0, ...}, 'ctd-techs-sandbox': {...}, 'kaveri-foods': {'skipped': 'waiting for CTD approval'}, ...}
workflow_timers   {'ctd-techs': 0, 'ctd-techs-sandbox': 0, 'kaveri-foods': {'skipped': 'waiting for CTD approval'},
                   'asha-textiles': {'skipped': 'waiting for CTD approval'}}
```

### Load check: 4 companies, 10 minutes

The PC was kept awake for the run (`SetThreadExecutionState`). A first try was cut short at 190 s when the PC went
into standby (Windows event Kernel-Power 507); it was clean up to then and was run again. The run that counts:

- **601 s, no pause over 30 s.**
- **Every company, every second or so**: `/auth/me` (sign-in on its own host), candidates, the jobs pipeline summary
  and the inbox count, all over `<slug>.localhost`.
- **Agents**: Autopilot "events" was run from the screen's endpoint for each company every minute (10 rounds). The
  in-app scheduler ran every job for every company throughout.

| Company | Requests | Answers | p95 | Agent runs |
|---|---|---|---|---|
| ctd-techs | 1524 | all 200 | 131 ms | 10 × 200 |
| ctd-techs-sandbox | 1524 | all 200 | 105 ms | 10 × 200 |
| kaveri-foods (own DB, waiting for CTD) | 1524 | 381 × 200 (`/auth/me`), 1143 × 403 CTD gate, as expected | 37 ms | 10 × 403 (gated, as expected) |
| asha-textiles (own DB, waiting for CTD) | 1524 | 381 × 200, 1143 × 403 CTD gate, as expected | 42 ms | 10 × 403 (gated, as expected) |

- **Unexpected answers: 0. Errors in the API log during the run: 0.**
- Each company signed in as its own admin (`…@ctdtechs.com`, `…@example.com`, `…@kaveri-foods.example`,
  `…@asha-textiles.example`).
- **Connections did not grow.** `pg_stat_activity` was sampled 38 times, every 15 s. Each company database held 2 the
  whole time. `hr_automation` held 6 the whole time. The control plane went from 4 to 5 once (one more pooled
  connection, then flat).

Note: agents did real work only for the two approved companies. Kaveri and Asha are not approved (owner decision), so
every agent run there stops at the CTD gate, both on the screen's endpoint and in the scheduler's
`'skipped': 'waiting for CTD approval'`. Agents running inside an approved dedicated database are covered by
`test_many_companies.py::test_scheduled_jobs_run_for_every_company_in_its_own_database`.

## Tests

- `test_company_rows.py` (9): one row per company for the three tables, enforced by the database. Settings of one
  company never reach another. The mailbox password is encrypted and unreadable across companies. Reading never
  creates a row.
- `test_many_companies.py` (11): **two real dedicated-database companies** are made with `provisioning.create_tenant`
  and dropped at the end. It checks:
  - each is served from its own database, and ctd-techs and the sandbox from the installation database;
  - the host name picks the company;
  - each signs in and sees only its own candidates;
  - one company's token never opens another, nor does a token without the company claim; the host wins over
    `X-Tenant-Slug`;
  - one company's API key never works in another;
  - raw SQL cannot read across companies (other database, and RLS inside it);
  - a company still being set up gets 503;
  - one pool per company, reused, closed when idle, capped;
  - migrations and scheduled jobs reach every company database.
- `test_signup.py`: the real sign-up in multi mode over HTTP. It makes a dedicated-database company, then:
  - its admin signs in on its own host (a wrong password and another host get 401);
  - gated pages are refused until the CTD code is entered, then open;
  - the welcome mail is sent.
- `test_company_files.py` (10): files go to the company's folder; another company's file cannot be reached; names
  cannot leave the folder; old files are still found; S3-compatible storage is one setting; every writer goes through
  the file store (source scan); `move-to-companies` plans per company.
- `test_part37_one_port_and_templates.py` (5): the gates and tenant-less paths behind `/_api`; built-in interview
  templates for every company, never replacing the company's own.
- Updated: `test_imap_poll.py`, `test_local_import.py` (per-company interval).

Full suite in batches of about 10 files (memory on this PC): see the commit message of part-37.6.

## What waits for AWS

See docs/FUTURE_WORK.md, "What still waits for AWS": real domains and TLS, the S3 bucket, `MASTER_KEY` and database
secrets in Secrets Manager, and RDS sizing with a proxy.
