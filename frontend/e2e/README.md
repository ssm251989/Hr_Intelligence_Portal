# Click crawler (Part 34)

Playwright opens the real app in Chromium as each role and goes through it:
- it opens every menu page and every Settings page;
- it clicks every button, link, tab and menu item once;
- it opens every dropdown and picks each option;
- it opens every dialog and closes it again.

For each click it records where it went and what went wrong: a wrong page, a page error, a console error, a failed API call, a blank screen, the text "undefined" or "NaN", a raw translation key, or a spinner still running after 15 s. It also checks:
- Hindi and Tamil, for English words left on each page;
- phone width (390 px), for sideways scrolling and whether the menu opens.

It works on the **sandbox company** (`ctd-techs-sandbox`), never on the live company. Any mail goes to Mailpit. It doesn't click buttons that change or send things (Delete, Send, Approve, Publish, Upload, Sign out...); the report lists those as `skipped`.

## 1. Start Mailpit, the API and the web app (three terminals)

```bash
# Mailpit - every mail lands at http://127.0.0.1:8025
C:/Users/Dell/AppData/Local/mailpit/mailpit.exe --smtp 127.0.0.1:1025 --listen 127.0.0.1:8025

# API (backend/): multi mode, so http://sandbox.localhost:8010 reaches the sandbox company
cd backend
TENANCY_MODE=multi DEV_MAIL_CAPTURE=127.0.0.1:1025 CORS_ORIGINS=http://127.0.0.1:5174 \
  .venv/Scripts/python -m uvicorn app.main:app --port 8010

# Web (frontend/)
cd frontend
VITE_API_BASE_URL=http://sandbox.localhost:8010 npx vite --port 5174 --host 127.0.0.1
```

Run only one API at a time. Every API process starts the in-app scheduler.

## 2. Sign-ins for each role (once, or when the tokens expire)

```bash
cd backend
PYTHONPATH=. .venv/Scripts/python ../frontend/e2e/tools/seed_roles.py
```

This invites `e2e.recruiter@example.com`, `e2e.hiring-manager@example.com` and `e2e.interviewer@example.com` in the sandbox, through the same API as Settings > People & access > Users. Their invite mails go to Mailpit.

For the employee role it uses an active sandbox employee who already has a login. If there is none, it sends the first active employee the app invite, the same "Send app invite" button HR uses. If the sandbox has no active employee, the employee role is skipped and the specs mark it as skipped.

It also switches page tours off for each of these people (the same "Don't show tours again" setting a person can choose), because a tour covers the buttons on a first visit.

It then writes the sign-in tokens to `e2e/.auth/tokens.json`, which is git-ignored. It refuses to run against any company that isn't a sandbox or e2e company. Windows can't resolve `sandbox.localhost`, so the script connects to 127.0.0.1 and sends the host name as a header. Chromium resolves it by itself.

**Browser:** Playwright's own Chromium (`npx playwright install chromium`). If that build isn't downloaded, the newest `chromium-*` in the Playwright browser folder is used. Set `E2E_CHROME=<path to chrome.exe>` to choose one.

## 3. Run

```bash
cd frontend
npm run e2e                                        # route map + everything + report
npx playwright test e2e/menu.spec.ts               # menu walk for every role (run this first: it saves each role's pages)
npx playwright test e2e/areas.spec.ts -g "hiring"  # one menu area (today / hiring / people / insights / admin)
npx playwright test e2e/areas.spec.ts -g "admin - admin"   # Settings: every catalog page
MSYS_NO_PATHCONV=1 E2E_PAGES=/settings/company/branding npx playwright test e2e/areas.spec.ts -g "admin - admin"  # one page
npx playwright test e2e/public.spec.ts             # signed out: login, forgot / set password, careers, candidate links
npx playwright test e2e/language.spec.ts           # Hindi + Tamil
npx playwright test e2e/phone.spec.ts              # 390 px
npm run e2e:report                                 # -> docs/ui/PART34_CLICK_REPORT.md
```

In Git Bash on Windows keep `MSYS_NO_PATHCONV=1` in front: otherwise a single path like `/screening/dashboard` is turned
into a Windows folder and no page matches (a comma-separated list is left alone).

Hindi / Tamil: a signed-in person's language is their own saved setting (the profile menu's Language), not the
browser's. language.spec.ts saves it through the same API for each role before walking the pages and sets English back
afterwards.

`e2e/remaining.md` (kept by hand) goes into the report under Totals: counts before / after and every failure left, with
its reason. Update it when a fix lands or a new failure is accepted.

Results build up in `e2e/results/` (`pages.jsonl`, `clicks.jsonl`, and `shots/` with a screenshot of every failure). Delete the folder to start a fresh report.

## What it never clicks

- Buttons that change data (delete, send, approve, reject, save, publish ...): listed as "skipped".
- Options in a dropdown inside a table row (a person's role, a row's status). Those save as soon as you pick. The first crawl changed two sandbox roles this way; they were put back through the Users API.
- Greyed-out options ("No saved views yet").

Clicking the tab or link of the page you are already on is fine ("already on this page"), not "dead".

## Expected destinations

`npm run e2e:map` (`e2e/tools/route-map.mjs`) reads the code and writes `e2e/route-map.json` and `docs/ui/PART34_ROUTE_MAP.md`. It covers the menu (`backend/app/platform/modules.py` and `src/layout/navConfig.ts`), the Settings catalog, the router, and every `to=` / `href=` / `navigate()` / `go()`.

A click is a **wrong page** when:
- its label is in the map and it lands somewhere else (plain labels such as "Open" or "Read" are not looked up: the card decides); or
- an "Open"-style button inside a card opens a Settings page that shares no word with the card's title or the button's own words. That's how the old "Logo & colours > Open -> Email templates" bug shows up.

## Before every pull request

Run at least the area you changed (see docs/WORKING_TOGETHER.md):

```bash
npx playwright test e2e/menu.spec.ts e2e/areas.spec.ts -g "<area>" && npm run e2e:report
```
