# Part 34 - click report

Built by `node e2e/tools/report.mjs` from the last crawl (2026-12-05 14:12).
Company: ctd-techs-sandbox. Screenshots are in frontend/e2e/results/shots on the machine that ran the crawl (not committed). Results: OK / wrong page (landed somewhere its label does not say) / error (page error, console error,
5xx, bad text) / dead (nothing happened) / skipped (changes data - not clicked) / check (4xx call or English words left - read it).

## Totals

- Pages opened: 729 - OK: 466 · check: 263
- Elements clicked: 2265 - OK: 1519 · error: 15 · skipped: 731

| Area | Pages | Elements | Failures |
|---|---|---|---|
| admin | 78 | 1137 | 15 |
| hiring | 43 | 548 | 0 |
| insights | 11 | 154 | 0 |
| language-hi | 174 | 0 | 0 |
| language-ta | 174 | 0 | 0 |
| menu | 101 | 50 | 0 |
| people | 3 | 36 | 0 |
| phone | 101 | 5 | 0 |
| signed-out | 14 | 14 | 0 |
| today | 30 | 321 | 0 |

## Before and after (Part 34.3)

| Crawl | Pages | Elements clicked | Failures | Notes |
|---|---|---|---|---|
| Run 1 (first crawl) | 728 | 1190 | 124 | page tours covered buttons for new people; the crawl picked roles in Settings > Users rows (sandbox roles restored the same day) |
| Run 2 (after the first fixes) | 645 | 1414 | 61 | |
| Run 3 (clean full crawl) | 739 | 2409 | 27 | Hindi / Tamil pages found to be in English: the crawler set only the browser's language |
| Final (this report) | see Totals | see Totals | 15 | all 15 are the one item below (permission codes) |

Fixed in Part 34.3, each with a test that failed first (backend `tests/test_part34_click_fixes.py`; frontend tests next
to each screen): Candidate emails 500; an admin could change their own role; HR agents "Open" on a job and the job
agent's link went to Page not found; "Read" on someone else's briefing -> Not found; Connect LinkedIn with no LinkedIn
app -> LinkedIn's error page; Mailboxes settings 500 (reading wrote); My profile > My interviews -> Page not found;
Set up templates / positions / online signing opened the Settings home and Home > Add offices opened Org structure;
the hiring manager's job-description scoring panel (every button 403); Analytics panel shown with Analytics off;
Setup wizard spinner forever after an error; a form inside a paragraph (console error); list toolbar English-only.
The crawler's own false alarms are fixed in e2e/lib (see e2e/README.md).

## Remaining - with reasons

| What | Rows | Why it stays | Where it goes |
|---|---|---|---|
| Settings > Roles > Edit permissions shows permission codes (e.g. `screening.view`) | 15 errors | On purpose today: permissions have no friendly names; the crawler flags it because the code is also a translation key | Part 35 (owner, 2026-12-05): friendly EN / HI / TA names for all ~220 permissions (35.4b) |
| English words on Hindi / Tamil pages | "to read" rows | Most are data (job titles, names, cities, skills). The rest - filter labels, status words, English month names in dates, some page text - is a translation job across ~70 pages | Owner list; Settings text is Part 35 |
| /reports: 404 GET /intelligence/reports | "to read" | Analytics is off for the sandbox; the Saved reports card hides itself on 403 / 404 by design | none |
| Settings > Integrations > File storage: 405 GET /settings/storage | "to read" | The usage endpoint was never built: files still live in several folders (Part 16.4's single storage layer did not land). The page says "Storage details aren't available yet." | Owner list (with the AWS / S3 phase) |
| Saving mailbox settings for the sandbox | not clicked (changes data) | Reading is fixed; saving needs the one-row hr_integrations table made per company | AWS phase (Part 30 decision 3) |
| Public pages with a made-up token (/status/not-a-real-token ...) | "to read" | 404 / 410 is the right answer for a link that does not exist | none |

## Failures (15)

| Page | Element | Role | Lang | Result | Went to | Expected | Detail | Screenshot |
|---|---|---|---|---|---|---|---|---|
| /settings/people/roles | Edit permissions (in "Admin & facilities") | admin | en | error | /settings/people/roles |  | opened dialog: Admin & facilities - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0001-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Agency Recruiter") | admin | en | error | /settings/people/roles |  | opened dialog: Agency Recruiter - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0002-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Auditor") | admin | en | error | /settings/people/roles |  | opened dialog: Auditor - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0003-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Candidate") | admin | en | error | /settings/people/roles |  | opened dialog: Candidate - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0004-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Employee") | admin | en | error | /settings/people/roles |  | opened dialog: Employee - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0005-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Finance") | admin | en | error | /settings/people/roles |  | opened dialog: Finance - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0006-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Helpdesk Agent") | admin | en | error | /settings/people/roles |  | opened dialog: Helpdesk Agent - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0007-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Hiring Manager") | admin | en | error | /settings/people/roles |  | opened dialog: Hiring Manager - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0008-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "HR Admin") | admin | en | error | /settings/people/roles |  | opened dialog: HR Admin - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0009-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "HRBP") | admin | en | error | /settings/people/roles |  | opened dialog: HRBP - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0010-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Interviewer") | admin | en | error | /settings/people/roles |  | opened dialog: Interviewer - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0011-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "IT") | admin | en | error | /settings/people/roles |  | opened dialog: IT - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0012-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Manager") | admin | en | error | /settings/people/roles |  | opened dialog: Manager - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0013-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Recruiter") | admin | en | error | /settings/people/roles |  | opened dialog: Recruiter - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0014-admin-settings-people-roles-Edit-permissions.png) |
| /settings/people/roles | Edit permissions (in "Super Admin") | admin | en | error | /settings/people/roles |  | opened dialog: Super Admin - raw key "screening.view" | [shot](../../frontend/e2e/results/shots/0015-admin-settings-people-roles-Edit-permissions.png) |

## To read (263) - 4xx calls, English words on Hindi / Tamil pages

| Page | Role | Lang | Detail |
|---|---|---|---|
| /reports | admin | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /reports | recruiter | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /reports | employee | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /status/not-a-real-token | signed_out | en | api_error: 404 GET /api/v1/public/status/not-a-real-token; api_error: 404 GET /api/v1/public/status/not-a-real-token |
| /bgv-vendor/not-a-real-token | signed_out | en | api_error: 410 GET /api/v1/public/bgv-vendor/not-a-real-token; api_error: 410 GET /api/v1/public/bgv-vendor/not-a-real-token |
| /salary-details/not-a-real-token | signed_out | en | api_error: 404 GET /api/v1/public/salary-details/not-a-real-token; api_error: 404 GET /api/v1/public/salary-details/not-a-real-token |
| /documents/not-a-real-token | signed_out | en | api_error: 404 GET /api/v1/public/documents/not-a-real-token; api_error: 404 GET /api/v1/public/documents/not-a-real-token |
| /joining/not-a-real-token | signed_out | en | api_error: 404 GET /api/v1/public/joining/not-a-real-token; api_error: 404 GET /api/v1/public/joining/not-a-real-token |
| /reports | admin | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /reports | recruiter | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /reports | hiring_manager | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /reports | employee | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /reports | admin | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /reports | recruiter | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /reports | hiring_manager | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /reports | employee | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /settings/onboarding/employees | admin | en | console_error: In HTML, %s cannot be a descendant of <%s>. This will cause a hydration error.%s <div> p     ...     <MuiList-root as="ul" className="MuiList-ro..." ref={null} ownerState={{dense:true, ...}}>       <Insertion>       <ul className="MuiList-ro...">         <ListItem divider={true} align |
| /settings/integrations/storage | admin | en | api_error: 405 GET /api/v1/settings/storage; api_error: 405 GET /api/v1/settings/storage |
| / | recruiter | hi | 40 English words left - least, one, legal, entity, and, location, mailbox, connected, for, outgoing, email, yet, Emails, can't, sent |
| /approvals | recruiter | hi | 12 English words left - Link, interviewer, Interviewer, employee, add, them, one, Todo, interviewers, Recruiter, Hiring, Manager |
| /me | recruiter | hi | 2 English words left - Recruiter, Aadhaar |
| /interviews/dashboard | recruiter | hi | 3 English words left - November, data, yet |
| /interviews/interviewers | recruiter | hi | 7 English words left - Hiring, Manager, Interviewer, Recruiter, Pool, Backend, Developer |
| /jobs | recruiter | hi | 29 English words left - Backend, Developer, Engineering, Chennai, Python, Jobs, Department, All, Departments, Total, data, yet, Interview, negotiation, manual |
| /candidates/dashboard | recruiter | hi | 21 English words left - November, Career, Portal, Python, Django, PostgreSQL, APIs, pytest, Kiran, Das, Backend, Developer, Nov, Connected, Last |
| /candidates/list | recruiter | hi | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /candidates/import | recruiter | hi | 6 English words left - Career, Portal, Local, Import, Monster, Shine |
| /screening/dashboard | recruiter | hi | 4 English words left - November, Total, Strong, fit |
| /screening/list | recruiter | hi | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /shortlisting/dashboard | recruiter | hi | 12 English words left - November, Total, Shortlisted, shortlisted, candidates, for, Backend, Developer, scored, above, Kiran, Das |
| /shortlisting/list | recruiter | hi | 12 English words left - Source, Location, Exp, min, max, Applied, from, Reset, Match, score, Shortlist, threshold |
| /employees | recruiter | hi | 4 English words left - Super, Admin, Interviewer, Recruiter |
| /autopilot | recruiter | hi | 40 English words left - Gets, interview, times, out, after, shortlist, prepares, them, for, you, jobs, scheduled, hand, Dec, Morning |
| /genai-usage | recruiter | hi | 7 English words left - Backend, Developer, recruitment, agents, platform, Kiran, Das |
| /reports | recruiter | hi | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /developers | recruiter | hi | 21 English words left - Proof, Nov, X-Signature, application, created, screened, interview, scheduled, decided, salary, bgv, offer, sent, signed, employee |
| / | employee | hi | 40 English words left - least, one, legal, entity, and, location, mailbox, connected, for, outgoing, email, yet, Emails, can't, sent |
| /approvals | employee | hi | 12 English words left - Link, interviewer, Interviewer, employee, add, them, one, Todo, interviewers, Recruiter, Hiring, Manager |
| /me | employee | hi | 1 English words left - Aadhaar |
| /interviews/dashboard | employee | hi | 3 English words left - November, data, yet |
| /interviews/interviewers | employee | hi | 7 English words left - Hiring, Manager, Interviewer, Recruiter, Pool, Backend, Developer |
| /jobs | employee | hi | 29 English words left - Backend, Developer, Engineering, Chennai, Python, Jobs, Department, All, Departments, Total, data, yet, Interview, negotiation, manual |
| /candidates/dashboard | employee | hi | 21 English words left - November, Career, Portal, Python, Django, PostgreSQL, APIs, pytest, Kiran, Das, Backend, Developer, Nov, Connected, Last |
| /candidates/list | employee | hi | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /candidates/import | employee | hi | 6 English words left - Career, Portal, Local, Import, Monster, Shine |
| /screening/dashboard | employee | hi | 4 English words left - November, Total, Strong, fit |
| /screening/list | employee | hi | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /shortlisting/dashboard | employee | hi | 12 English words left - November, Total, Shortlisted, shortlisted, candidates, for, Backend, Developer, scored, above, Kiran, Das |
| /shortlisting/list | employee | hi | 12 English words left - Source, Location, Exp, min, max, Applied, from, Reset, Match, score, Shortlist, threshold |
| /employees | employee | hi | 4 English words left - Super, Admin, Interviewer, Recruiter |
| /autopilot | employee | hi | 40 English words left - Gets, interview, times, out, after, shortlist, prepares, them, for, you, jobs, scheduled, hand, Dec, Morning |
| /genai-usage | employee | hi | 7 English words left - Backend, Developer, recruitment, agents, platform, Kiran, Das |
| /reports | employee | hi | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /developers | employee | hi | 21 English words left - Proof, Nov, X-Signature, application, created, screened, interview, scheduled, decided, salary, bgv, offer, sent, signed, employee |
| /forgot-password | signed_out | hi | 3 English words left - Settings, People, access |
| /careers | signed_out | hi | 8 English words left - Backend, Developer, Engineering, Chennai, yrs, Python, Django, PostgreSQL |
| / | recruiter | ta | 40 English words left - least, one, legal, entity, and, location, mailbox, connected, for, outgoing, email, yet, Emails, can't, sent |
| /approvals | recruiter | ta | 12 English words left - Link, interviewer, Interviewer, employee, add, them, one, Todo, interviewers, Recruiter, Hiring, Manager |
| /me | recruiter | ta | 2 English words left - Recruiter, Aadhaar |
| /interviews/dashboard | recruiter | ta | 3 English words left - November, data, yet |
| /interviews/interviewers | recruiter | ta | 7 English words left - Hiring, Manager, Interviewer, Recruiter, Pool, Backend, Developer |
| /jobs | recruiter | ta | 32 English words left - Backend, Developer, Engineering, Chennai, Python, Jobs, Department, All, Departments, Total, Leaflet, OpenStreetMap, contributors, data, yet |
| /candidates/dashboard | recruiter | ta | 21 English words left - November, Career, Portal, Python, Django, PostgreSQL, APIs, pytest, Kiran, Das, Backend, Developer, Nov, Connected, Last |
| /candidates/list | recruiter | ta | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /candidates/import | recruiter | ta | 6 English words left - Career, Portal, Local, Import, Monster, Shine |
| /screening/dashboard | recruiter | ta | 4 English words left - November, Total, Strong, fit |
| /screening/list | recruiter | ta | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /shortlisting/dashboard | recruiter | ta | 12 English words left - November, Total, Shortlisted, shortlisted, candidates, for, Backend, Developer, scored, above, Kiran, Das |
| /shortlisting/list | recruiter | ta | 12 English words left - Source, Location, Exp, min, max, Applied, from, Reset, Match, score, Shortlist, threshold |
| /employees | recruiter | ta | 4 English words left - Super, Admin, Interviewer, Recruiter |
| /autopilot | recruiter | ta | 40 English words left - Gets, interview, times, out, after, shortlist, prepares, them, for, you, jobs, scheduled, hand, Dec, Morning |
| /genai-usage | recruiter | ta | 7 English words left - Backend, Developer, recruitment, agents, platform, Kiran, Das |
| /reports | recruiter | ta | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /developers | recruiter | ta | 21 English words left - Proof, Nov, X-Signature, application, created, screened, interview, scheduled, decided, salary, bgv, offer, sent, signed, employee |
| / | employee | ta | 40 English words left - least, one, legal, entity, and, location, mailbox, connected, for, outgoing, email, yet, Emails, can't, sent |
| /approvals | employee | ta | 12 English words left - Link, interviewer, Interviewer, employee, add, them, one, Todo, interviewers, Recruiter, Hiring, Manager |
| /me | employee | ta | 1 English words left - Aadhaar |
| /interviews/dashboard | employee | ta | 3 English words left - November, data, yet |
| /interviews/interviewers | employee | ta | 7 English words left - Hiring, Manager, Interviewer, Recruiter, Pool, Backend, Developer |
| /jobs | employee | ta | 29 English words left - Backend, Developer, Engineering, Chennai, Python, Jobs, Department, All, Departments, Total, data, yet, Interview, negotiation, manual |
| /candidates/dashboard | employee | ta | 21 English words left - November, Career, Portal, Python, Django, PostgreSQL, APIs, pytest, Kiran, Das, Backend, Developer, Nov, Connected, Last |
| /candidates/list | employee | ta | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /candidates/import | employee | ta | 6 English words left - Career, Portal, Local, Import, Monster, Shine |
| /screening/dashboard | employee | ta | 4 English words left - November, Total, Strong, fit |
| /screening/list | employee | ta | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /shortlisting/dashboard | employee | ta | 12 English words left - November, Total, Shortlisted, shortlisted, candidates, for, Backend, Developer, scored, above, Kiran, Das |
| /shortlisting/list | employee | ta | 12 English words left - Source, Location, Exp, min, max, Applied, from, Reset, Match, score, Shortlist, threshold |
| /employees | employee | ta | 4 English words left - Super, Admin, Interviewer, Recruiter |
| /autopilot | employee | ta | 40 English words left - Gets, interview, times, out, after, shortlist, prepares, them, for, you, jobs, scheduled, hand, Dec, Morning |
| /genai-usage | employee | ta | 7 English words left - Backend, Developer, recruitment, agents, platform, Kiran, Das |
| /reports | employee | ta | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /developers | employee | ta | 21 English words left - Proof, Nov, X-Signature, application, created, screened, interview, scheduled, decided, salary, bgv, offer, sent, signed, employee |
| /forgot-password | signed_out | ta | 3 English words left - Settings, People, access |
| /careers | signed_out | ta | 8 English words left - Backend, Developer, Engineering, Chennai, yrs, Python, Django, PostgreSQL |
| /reports | hiring_manager | en | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /interviews/dashboard | hiring_manager | hi | 3 English words left - November, data, yet |
| /interviews/interviewers | hiring_manager | hi | 7 English words left - Hiring, Manager, Interviewer, Recruiter, Pool, Backend, Developer |
| /jobs | hiring_manager | hi | 29 English words left - Backend, Developer, Engineering, Chennai, Python, Jobs, Department, All, Departments, Total, data, yet, Interview, negotiation, manual |
| /candidates/dashboard | hiring_manager | hi | 21 English words left - November, Career, Portal, Python, Django, PostgreSQL, APIs, pytest, Kiran, Das, Backend, Developer, Nov, Connected, Last |
| /candidates/list | hiring_manager | hi | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /candidates/import | hiring_manager | hi | 6 English words left - Career, Portal, Local, Import, Monster, Shine |
| /screening/dashboard | hiring_manager | hi | 4 English words left - November, Total, Strong, fit |
| /screening/list | hiring_manager | hi | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /shortlisting/dashboard | hiring_manager | hi | 12 English words left - November, Total, Shortlisted, shortlisted, candidates, for, Backend, Developer, scored, above, Kiran, Das |
| /shortlisting/list | hiring_manager | hi | 12 English words left - Source, Location, Exp, min, max, Applied, from, Reset, Match, score, Shortlist, threshold |
| /autopilot | hiring_manager | hi | 40 English words left - Gets, interview, times, out, after, shortlist, prepares, them, for, you, jobs, scheduled, hand, Dec, approval |
| /reports | hiring_manager | hi | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /interviews/dashboard | hiring_manager | ta | 3 English words left - November, data, yet |
| /interviews/interviewers | hiring_manager | ta | 7 English words left - Hiring, Manager, Interviewer, Recruiter, Pool, Backend, Developer |
| /jobs | hiring_manager | ta | 29 English words left - Backend, Developer, Engineering, Chennai, Python, Jobs, Department, All, Departments, Total, data, yet, Interview, negotiation, manual |
| /candidates/dashboard | hiring_manager | ta | 21 English words left - November, Career, Portal, Python, Django, PostgreSQL, APIs, pytest, Kiran, Das, Backend, Developer, Nov, Connected, Last |
| /candidates/list | hiring_manager | ta | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /candidates/import | hiring_manager | ta | 6 English words left - Career, Portal, Local, Import, Monster, Shine |
| /screening/dashboard | hiring_manager | ta | 4 English words left - November, Total, Strong, fit |
| /screening/list | hiring_manager | ta | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /shortlisting/dashboard | hiring_manager | ta | 12 English words left - November, Total, Shortlisted, shortlisted, candidates, for, Backend, Developer, scored, above, Kiran, Das |
| /shortlisting/list | hiring_manager | ta | 12 English words left - Source, Location, Exp, min, max, Applied, from, Reset, Match, score, Shortlist, threshold |
| /autopilot | hiring_manager | ta | 40 English words left - Gets, interview, times, out, after, shortlist, prepares, them, for, you, jobs, scheduled, hand, Dec, approval |
| /reports | hiring_manager | ta | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| / | admin | hi | 40 English words left - least, one, legal, entity, and, location, mailbox, connected, for, outgoing, email, yet, Emails, can't, sent |
| /approvals | admin | hi | 12 English words left - Link, interviewer, Interviewer, employee, add, them, one, Todo, interviewers, Recruiter, Hiring, Manager |
| /me | admin | hi | 1 English words left - Aadhaar |
| /interviews/dashboard | admin | hi | 3 English words left - November, data, yet |
| /interviews/interviewers | admin | hi | 7 English words left - Hiring, Manager, Interviewer, Recruiter, Pool, Backend, Developer |
| /jobs | admin | hi | 32 English words left - Backend, Developer, Engineering, Chennai, Python, Jobs, Department, All, Departments, Total, Leaflet, OpenStreetMap, contributors, data, yet |
| /candidates/dashboard | admin | hi | 21 English words left - November, Career, Portal, Python, Django, PostgreSQL, APIs, pytest, Kiran, Das, Backend, Developer, Nov, Connected, Last |
| /candidates/list | admin | hi | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /candidates/import | admin | hi | 6 English words left - Career, Portal, Local, Import, Monster, Shine |
| /screening/dashboard | admin | hi | 4 English words left - November, Total, Strong, fit |
| /screening/list | admin | hi | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /shortlisting/dashboard | admin | hi | 12 English words left - November, Total, Shortlisted, shortlisted, candidates, for, Backend, Developer, scored, above, Kiran, Das |
| /shortlisting/list | admin | hi | 12 English words left - Source, Location, Exp, min, max, Applied, from, Reset, Match, score, Shortlist, threshold |
| /employees | admin | hi | 4 English words left - Super, Admin, Interviewer, Recruiter |
| /autopilot | admin | hi | 40 English words left - Gets, interview, times, out, after, shortlist, prepares, them, for, you, jobs, scheduled, hand, Dec, Morning |
| /genai-usage | admin | hi | 7 English words left - Backend, Developer, recruitment, agents, platform, Kiran, Das |
| /reports | admin | hi | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /developers | admin | hi | 21 English words left - Proof, Nov, X-Signature, application, created, screened, interview, scheduled, decided, salary, bgv, offer, sent, signed, employee |
| /settings/company/profile | admin | hi | 40 English words left - Company, The, month, your, financial, year, starts, India, April, Budgets, yearly, reports, leave, and, hike |
| /settings/company/branding | admin | hi | 7 English words left - WebP, Name, Primary, color, Gradient, from, Save |
| /settings/company/offices | admin | hi | 11 English words left - Core, Departments, Name, Add, department, Positions, Code, Title, position, positions, yet |
| /settings/company/languages | admin | hi | 1 English words left - English |
| /settings/company/policies | admin | hi | 1 English words left - docx |
| /settings/company/modules | admin | hi | 6 English words left - Techs, Jobs, Candidates, Screening, Interviews, Documents |
| /settings/people/users | admin | hi | 12 English words left - Super, Admin, Recruiter, Hiring, Manager, Interviewer, Users, Select, user, manage, their, roles |
| /settings/people/roles | admin | hi | 18 English words left - Admin, facilities, system, permission, Edit, permissions, Agency, Recruiter, Auditor, Candidate, Employee, Finance, Helpdesk, Agent, Hiring |
| /settings/people/two-step | admin | hi | 14 English words left - Two, step, Super, Admin, Recruiter, Hiring, Manager, Interviewer, Users, Select, user, manage, their, roles |
| /settings/people/signin | admin | hi | 40 English words left - Advanced, Make, step, verification, available, While, off, nobody, asked, for, code, and, the, screens, are |
| /settings/people/review | admin | hi | 15 English words left - Who, can, see, salary, Aadhaar, pick, permission, and, every, user, who, currently, holds, Choose, Look |
| /settings/hiring/stages | admin | hi | 40 English words left - Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview, Scheduled |
| /settings/hiring/scoring | admin | hi | 1 English words left - Enter |
| /settings/hiring/screening | admin | hi | 40 English words left - Background, checks, Days, vendor's, secure, link, works, shows, only, that, candidate's, documents, and, takes, their |
| /settings/hiring/interviews | admin | hi | 40 English words left - Interview, Negotiation, Where, interviewer, availability, read, from, Automatic, interview, slot, negotiation, How, many, extra, days |
| /settings/hiring/availability | admin | hi | 16 English words left - Interviewer, availability, recruitment, negotiation, internal, email, Name, Save, Offer, components, fixed, amount, Code, Amount, Add |
| /settings/hiring/offers | admin | hi | 40 English words left - Offers, Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview |
| /settings/hiring/bgv | admin | hi | 40 English words left - Bgv, Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview |
| /settings/hiring/documents | admin | hi | 40 English words left - Documents, Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview |
| /settings/hiring/contacts | admin | hi | 40 English words left - Contacts, Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview |
| /settings/hiring/budgets | admin | hi | 40 English words left - Budgets, Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview |
| /settings/hiring/closed-jobs | admin | hi | 40 English words left - Candidates, Removed, candidates, stay, the, Recycle, bin, this, many, days, then, are, deleted, for, good |
| /settings/hiring/careers | admin | hi | 24 English words left - Careers, site, Benefits, shown, your, careers, list, title, body, emoji, benefits, section, Questions, and, answers |
| /settings/onboarding/plans | admin | hi | 1 English words left - Plans |
| /settings/onboarding/employee-rules | admin | hi | 8 English words left - first, last, Asha, Verma, Employee, Interviewer, Manager, Hiring |
| /settings/onboarding/joining-form | admin | hi | 2 English words left - Joining, form |
| /settings/onboarding/documents | admin | hi | 1 English words left - Documents |
| /settings/onboarding/leavers | admin | hi | 1 English words left - Leavers |
| /settings/onboarding/fields | admin | hi | 10 English words left - candidate, Field, code, text, Add, field, custom, fields, for, yet |
| /settings/onboarding/org | admin | hi | 11 English words left - Core, Departments, Name, Add, department, Positions, Code, Title, position, positions, yet |
| /settings/onboarding/employees | admin | hi | 11 English words left; console_error: In HTML, %s cannot be a descendant of <%s>. This will cause a hydration error.%s <div> p     ...     <MuiList-root as="ul" className="MuiList-ro..." ref={null} ownerState={{dense:true, ...}}>       <Insertion>       <ul className="MuiList-ro...">         <ListIt - Core, First, name, Last, Add, employee, active, pan, Reveal, audited, Recruiter |
| /settings/communication/mailboxes | admin | hi | 4 English words left - Zoho, Not, connected, Connect |
| /settings/communication/templates | admin | hi | 27 English words left - Congratulations, welcome, Sent, with, the, offer, congratulations, onboarding, steps, and, people, contact, Exit, letters, Offer |
| /settings/communication/email-design | admin | hi | 16 English words left - Confetti, Fireworks, Balloons, Welcome, wave, sparkle, confetti, Junior, Developer, your, offer, letter, please, review, and |
| /settings/communication/log | admin | hi | 33 English words left - You're, invited, hiring, failed, The, company, mailbox, sending, email, isn't, connected, yet, Resend, Your, briefing |
| /settings/communication/unsubscribed | admin | hi | 2 English words left - suppressed, addresses |
| /settings/integrations/connections | admin | hi | 4 English words left - platform, key, anthropic, Dec |
| /settings/integrations/test-email | admin | hi | 4 English words left - Workspace, example, com, mailpit |
| /settings/integrations/ai | admin | hi | 40 English words left - sk-ant, KgAA, Dec, claude-sonnet-, claude-haiku-, claude-opus-, claude-fable-, drafting, recruitment, Resume, screening, Interview, kit, generation, One-line |
| /settings/integrations/calendars | admin | hi | 1 English words left - Calendar |
| /settings/integrations/maps | admin | hi | 37 English words left - Maps, The, countries, addresses, are, looked, Office, and, address, search, maps, Look, online, OpenStreetMap, when |
| /settings/integrations/storage | admin | hi | api_error: 405 GET /api/v1/settings/storage; api_error: 405 GET /api/v1/settings/storage |
| /settings/integrations/job-boards | admin | hi | 8 English words left - Recruiter, System, Connect, Talent, Solutions, Resdex, Monster, Shine |
| /settings/automation/approvals | admin | hi | 3 English words left - workflows, defined, yet |
| /settings/data/fields | admin | hi | 10 English words left - candidate, Field, code, text, Add, field, custom, fields, for, yet |
| /settings/data/lists | admin | hi | 6 English words left - Asset, Category, Code, Label, Add, value |
| /settings/data/numbering | admin | hi | 10 English words left - Numbering, sequences, pattern, example, Key, Pattern, Define, Get, next, value |
| /settings/data/imports | admin | hi | 4 English words left - Interviewer, Pool, Mails, xlsx |
| /settings/data/samples | admin | hi | 21 English words left - policy, handbook, sample, employee, leave, notice, period, salary, dates, travel, work, from, home, probation, Upload |
| /settings/data/privacy | admin | hi | 20 English words left - Privacy, Data, principal, requests, open, People, can, raise, one, from, the, privacy, notice, link, careers |
| /settings/data/audit | admin | hi | 40 English words left - Dec, Interviewers, linked, Interviewer, availability, key, removed, Sensitive, field, revealed, Employee, format, changed, Availability, saved |
| /settings/data/health | admin | hi | 40 English words left - Dec, Database, answers, mailbox, connected, for, outgoing, email, yet, calls, the, last, hours, Files, are |
| /settings/advanced/all | admin | hi | 40 English words left - Accessibility, Turn, off, animations, and, celebrations, All, motion, the, app, for, this, user, Don't, start |
| /settings/advanced/licence | admin | hi | 3 English words left - Techs, json, sig |
| / | admin | ta | 40 English words left - least, one, legal, entity, and, location, mailbox, connected, for, outgoing, email, yet, Emails, can't, sent |
| /approvals | admin | ta | 11 English words left - Link, interviewer, Interviewer, employee, add, them, one, Todo, interviewers, Hiring, Manager |
| /me | admin | ta | 1 English words left - Aadhaar |
| /interviews/dashboard | admin | ta | 3 English words left - November, data, yet |
| /interviews/interviewers | admin | ta | 7 English words left - Hiring, Manager, Interviewer, Recruiter, Pool, Backend, Developer |
| /jobs | admin | ta | 32 English words left - Backend, Developer, Engineering, Chennai, Python, Jobs, Department, All, Departments, Total, Leaflet, OpenStreetMap, contributors, data, yet |
| /candidates/dashboard | admin | ta | 21 English words left - November, Career, Portal, Python, Django, PostgreSQL, APIs, pytest, Kiran, Das, Backend, Developer, Nov, Connected, Last |
| /candidates/list | admin | ta | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /candidates/import | admin | ta | 6 English words left - Career, Portal, Local, Import, Monster, Shine |
| /screening/dashboard | admin | ta | 4 English words left - November, Total, Strong, fit |
| /screening/list | admin | ta | 20 English words left - Job, Status, Source, Location, Exp, min, max, Applied, from, Reset, Kiran, Das, Backend, Developer, Nov |
| /shortlisting/dashboard | admin | ta | 12 English words left - November, Total, Shortlisted, shortlisted, candidates, for, Backend, Developer, scored, above, Kiran, Das |
| /shortlisting/list | admin | ta | 12 English words left - Source, Location, Exp, min, max, Applied, from, Reset, Match, score, Shortlist, threshold |
| /employees | admin | ta | 4 English words left - Super, Admin, Interviewer, Recruiter |
| /autopilot | admin | ta | 40 English words left - Gets, interview, times, out, after, shortlist, prepares, them, for, you, jobs, scheduled, hand, Dec, Morning |
| /genai-usage | admin | ta | 7 English words left - Backend, Developer, recruitment, agents, platform, Kiran, Das |
| /reports | admin | ta | api_error: 404 GET /api/v1/intelligence/reports; api_error: 404 GET /api/v1/intelligence/reports |
| /developers | admin | ta | 21 English words left - Proof, Nov, X-Signature, application, created, screened, interview, scheduled, decided, salary, bgv, offer, sent, signed, employee |
| /settings/company/profile | admin | ta | 40 English words left - Company, The, month, your, financial, year, starts, India, April, Budgets, yearly, reports, leave, and, hike |
| /settings/company/branding | admin | ta | 7 English words left - WebP, Name, Primary, color, Gradient, from, Save |
| /settings/company/offices | admin | ta | 11 English words left - Core, Departments, Name, Add, department, Positions, Code, Title, position, positions, yet |
| /settings/company/languages | admin | ta | 1 English words left - English |
| /settings/company/policies | admin | ta | 1 English words left - docx |
| /settings/company/modules | admin | ta | 6 English words left - Techs, Jobs, Candidates, Screening, Interviews, Documents |
| /settings/people/users | admin | ta | 12 English words left - Super, Admin, Recruiter, Hiring, Manager, Interviewer, Users, Select, user, manage, their, roles |
| /settings/people/roles | admin | ta | 18 English words left - Admin, facilities, system, permission, Edit, permissions, Agency, Recruiter, Auditor, Candidate, Employee, Finance, Helpdesk, Agent, Hiring |
| /settings/people/two-step | admin | ta | 14 English words left - Two, step, Super, Admin, Recruiter, Hiring, Manager, Interviewer, Users, Select, user, manage, their, roles |
| /settings/people/signin | admin | ta | 40 English words left - Advanced, Make, step, verification, available, While, off, nobody, asked, for, code, and, the, screens, are |
| /settings/people/review | admin | ta | 15 English words left - Who, can, see, salary, Aadhaar, pick, permission, and, every, user, who, currently, holds, Choose, Look |
| /settings/hiring/stages | admin | ta | 40 English words left - Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview, Scheduled |
| /settings/hiring/scoring | admin | ta | 1 English words left - Enter |
| /settings/hiring/screening | admin | ta | 40 English words left - Background, checks, Days, vendor's, secure, link, works, shows, only, that, candidate's, documents, and, takes, their |
| /settings/hiring/interviews | admin | ta | 40 English words left - Interview, Negotiation, Where, interviewer, availability, read, from, Automatic, interview, slot, negotiation, How, many, extra, days |
| /settings/hiring/availability | admin | ta | 16 English words left - Interviewer, availability, recruitment, negotiation, internal, email, Name, Save, Offer, components, fixed, amount, Code, Amount, Add |
| /settings/hiring/offers | admin | ta | 40 English words left - Offers, Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview |
| /settings/hiring/bgv | admin | ta | 40 English words left - Bgv, Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview |
| /settings/hiring/documents | admin | ta | 40 English words left - Documents, Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview |
| /settings/hiring/contacts | admin | ta | 40 English words left - Contacts, Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview |
| /settings/hiring/budgets | admin | ta | 40 English words left - Budgets, Default, Hiring, Pipeline, default, Received, applied, received, Screened, screening, screened, Selected, Rejected, rejected, Interview |
| /settings/hiring/closed-jobs | admin | ta | 40 English words left - Candidates, Removed, candidates, stay, the, Recycle, bin, this, many, days, then, are, deleted, for, good |
| /settings/hiring/careers | admin | ta | 24 English words left - Careers, site, Benefits, shown, your, careers, list, title, body, emoji, benefits, section, Questions, and, answers |
| /settings/onboarding/plans | admin | ta | 1 English words left - Plans |
| /settings/onboarding/employee-rules | admin | ta | 8 English words left - first, last, Asha, Verma, Employee, Interviewer, Manager, Hiring |
| /settings/onboarding/joining-form | admin | ta | 2 English words left - Joining, form |
| /settings/onboarding/documents | admin | ta | 1 English words left - Documents |
| /settings/onboarding/leavers | admin | ta | 1 English words left - Leavers |
| /settings/onboarding/fields | admin | ta | 10 English words left - candidate, Field, code, text, Add, field, custom, fields, for, yet |
| /settings/onboarding/org | admin | ta | 11 English words left - Core, Departments, Name, Add, department, Positions, Code, Title, position, positions, yet |
| /settings/onboarding/employees | admin | ta | 11 English words left; console_error: In HTML, %s cannot be a descendant of <%s>. This will cause a hydration error.%s <div> p     ...     <MuiList-root as="ul" className="MuiList-ro..." ref={null} ownerState={{dense:true, ...}}>       <Insertion>       <ul className="MuiList-ro...">         <ListIt - Core, First, name, Last, Add, employee, active, pan, Reveal, audited, Recruiter |
| /settings/communication/mailboxes | admin | ta | 4 English words left - Zoho, Not, connected, Connect |
| /settings/communication/templates | admin | ta | 27 English words left - Congratulations, welcome, Sent, with, the, offer, congratulations, onboarding, steps, and, people, contact, Exit, letters, Offer |
| /settings/communication/email-design | admin | ta | 16 English words left - Confetti, Fireworks, Balloons, Welcome, wave, sparkle, confetti, Junior, Developer, your, offer, letter, please, review, and |
| /settings/communication/log | admin | ta | 33 English words left - You're, invited, hiring, failed, The, company, mailbox, sending, email, isn't, connected, yet, Resend, Your, briefing |
| /settings/communication/unsubscribed | admin | ta | 2 English words left - suppressed, addresses |
| /settings/integrations/connections | admin | ta | 4 English words left - platform, key, anthropic, Dec |
| /settings/integrations/test-email | admin | ta | 4 English words left - Workspace, example, com, mailpit |
| /settings/integrations/ai | admin | ta | 40 English words left - sk-ant, KgAA, Dec, claude-sonnet-, claude-haiku-, claude-opus-, claude-fable-, drafting, recruitment, Resume, screening, Interview, kit, generation, One-line |
| /settings/integrations/calendars | admin | ta | 1 English words left - Calendar |
| /settings/integrations/maps | admin | ta | 37 English words left - Maps, The, countries, addresses, are, looked, Office, and, address, search, maps, Look, online, OpenStreetMap, when |
| /settings/integrations/storage | admin | ta | api_error: 405 GET /api/v1/settings/storage; api_error: 405 GET /api/v1/settings/storage |
| /settings/integrations/job-boards | admin | ta | 8 English words left - Recruiter, System, Connect, Talent, Solutions, Resdex, Monster, Shine |
| /settings/automation/approvals | admin | ta | 3 English words left - workflows, defined, yet |
| /settings/data/fields | admin | ta | 10 English words left - candidate, Field, code, text, Add, field, custom, fields, for, yet |
| /settings/data/lists | admin | ta | 6 English words left - Asset, Category, Code, Label, Add, value |
| /settings/data/numbering | admin | ta | 10 English words left - Numbering, sequences, pattern, example, Key, Pattern, Define, Get, next, value |
| /settings/data/imports | admin | ta | 4 English words left - Interviewer, Pool, Mails, xlsx |
| /settings/data/samples | admin | ta | 21 English words left - policy, handbook, sample, employee, leave, notice, period, salary, dates, travel, work, from, home, probation, Upload |
| /settings/data/privacy | admin | ta | 20 English words left - Privacy, Data, principal, requests, open, People, can, raise, one, from, the, privacy, notice, link, careers |
| /settings/data/audit | admin | ta | 40 English words left - Dec, Interviewers, linked, Interviewer, availability, key, removed, Sensitive, field, revealed, Employee, format, changed, Availability, saved |
| /settings/data/health | admin | ta | 40 English words left - Dec, Database, answers, mailbox, connected, for, outgoing, email, yet, calls, the, last, hours, Files, are |
| /settings/advanced/all | admin | ta | 40 English words left - Accessibility, Turn, off, animations, and, celebrations, All, motion, the, app, for, this, user, Don't, start |
| /settings/advanced/licence | admin | ta | 3 English words left - Techs, json, sig |

## Every element

| Area | Page | Element | Role | Result | Went to / opened |
|---|---|---|---|---|---|
| menu | (menu) | Home | admin | OK | / |
| menu | (menu) | My approvals 4 | admin | OK | /approvals |
| menu | (menu) | My profile | admin | OK | /me |
| menu | (menu) | HR agents | admin | OK | /autopilot |
| menu | (menu) | Jobs | admin | OK | /jobs |
| menu | (menu) | Candidate emails | admin | OK | /hr-inbox |
| menu | (menu) | Agencies | admin | OK | /agencies |
| menu | (menu) | Employees | admin | OK | /employees |
| menu | (menu) | All reports | admin | OK | /reports |
| menu | (menu) | AI Intelligence usage | admin | OK | /genai-usage |
| menu | (menu) | Setup checklist | admin | OK | /setup |
| menu | (menu) | Settings | admin | OK | /settings |
| menu | (menu) | Developers | admin | OK | /developers |
| menu | (menu) | Home | recruiter | OK | / |
| menu | (menu) | My approvals 4 | recruiter | OK | /approvals |
| menu | (menu) | My profile | recruiter | OK | /me |
| menu | (menu) | HR agents | recruiter | OK | /autopilot |
| menu | (menu) | Jobs | recruiter | OK | /jobs |
| menu | (menu) | Candidate emails | recruiter | OK | /hr-inbox |
| menu | (menu) | Agencies | recruiter | OK | /agencies |
| menu | (menu) | Employees | recruiter | OK | /employees |
| menu | (menu) | All reports | recruiter | OK | /reports |
| menu | (menu) | AI Intelligence usage | recruiter | OK | /genai-usage |
| menu | (menu) | Setup checklist | recruiter | OK | /setup |
| menu | (menu) | Settings | recruiter | OK | /settings |
| menu | (menu) | Developers | recruiter | OK | /developers |
| menu | (menu) | Home | interviewer | OK | / |
| menu | (menu) | My approvals | interviewer | OK | /approvals |
| menu | (menu) | My interviews | interviewer | OK | /interviews/my |
| menu | (menu) | My availability | interviewer | OK | /interviews/availability |
| menu | (menu) | Home | employee | OK | / |
| menu | (menu) | My approvals 4 | employee | OK | /approvals |
| menu | (menu) | My profile | employee | OK | /me |
| menu | (menu) | HR agents | employee | OK | /autopilot |
| menu | (menu) | Jobs | employee | OK | /jobs |
| menu | (menu) | Candidate emails | employee | OK | /hr-inbox |
| menu | (menu) | Agencies | employee | OK | /agencies |
| menu | (menu) | Employees | employee | OK | /employees |
| menu | (menu) | All reports | employee | OK | /reports |
| menu | (menu) | AI Intelligence usage | employee | OK | /genai-usage |
| menu | (menu) | Setup checklist | employee | OK | /setup |
| menu | (menu) | Settings | employee | OK | /settings |
| menu | (menu) | Developers | employee | OK | /developers |
| signed-out | /login | English | signed_out | skipped | not on the page after reload |
| signed-out | /login | Sign in | signed_out | OK |  |
| signed-out | /login | Forgot password? | signed_out | OK | /forgot-password |
| signed-out | /forgot-password | English | signed_out | skipped | not on the page after reload |
| signed-out | /forgot-password | Back to sign in | signed_out | OK | /login |
| signed-out | /set-password | English | signed_out | skipped | not on the page after reload |
| signed-out | /signup | English | signed_out | skipped | not on the page after reload |
| signed-out | /signup | Create my company | signed_out | OK |  |
| signed-out | /signup | Already have an account? Sign in | signed_out | OK | /login |
| signed-out | /careers | Sandbox careers | signed_out | OK | already on this page |
| signed-out | /careers | English | signed_out | skipped | not on the page after reload |
| signed-out | /careers | Sandbox Backend Developer Engineering Chennai 2-7 yrs Skills: Python, Django, Po | signed_out | skipped | not on the page after reload |
| signed-out | /careers/privacy | Sandbox careers | signed_out | OK | /careers |
| signed-out | /careers/privacy | English | signed_out | skipped | not on the page after reload |
| phone | / | Open menu | admin | OK |  |
| phone | / | Open menu | recruiter | OK |  |
| phone | / | Open menu | hiring_manager | OK |  |
| phone | / | Open menu | interviewer | OK |  |
| phone | / | Open menu | employee | OK |  |
| today | /approvals | Show me how | admin | OK | opened dialog: How this page works |
| today | /approvals | Refresh | admin | OK |  |
| today | /approvals | Open | admin | OK | /interviews/interviewers |
| today | /approvals | Open | admin | OK | /interviews/interviewers |
| today | /approvals | Open | admin | OK | /interviews/interviewers |
| today | /approvals | Open | admin | OK | /interviews/interviewers |
| today | /interviews/dashboard | Show me how | admin | OK | opened dialog: How this page works |
| today | /interviews/dashboard | Refresh | admin | OK |  |
| today | /interviews/dashboard | Open this week's calendar | admin | OK | /interviews/list?view=week |
| today | /interviews/dashboard | Last month | admin | skipped | not on the page after reload |
| today | /interviews/dashboard | 0 Interviews booked this month, 0% vs November 2026 | admin | OK | /interviews/list?view=week |
| today | /interviews/dashboard | 0 Interviews coming up | admin | OK | /interviews/list?status=upcoming |
| today | /interviews/dashboard | 0 Interviews done, 0% vs November 2026 | admin | OK | /interviews/list |
| today | /interviews/dashboard | 0 Candidates passed, 0% vs November 2026 | admin | OK | /interviews/list?status=selected |
| today | /interviews/dashboard | 0 Candidates not passed, 0% vs November 2026 | admin | OK | /interviews/list?status=rejected |
| today | /interviews/dashboard | Go to the interview list | admin | OK | /interviews/list |
| today | /interviews/list | Show me how | admin | OK | opened dialog: How this page works |
| today | /interviews/list | Book an interview | admin | OK | opened dialog: Book an interview |
| today | /interviews/list | ​ | admin | skipped | not on the page after reload |
| today | /interviews/list | ​ | admin | skipped | not on the page after reload |
| today | /interviews/list | ​ | admin | skipped | not on the page after reload |
| today | /interviews/list | ​ | admin | skipped | not on the page after reload |
| today | /interviews/list | Table | admin | OK |  |
| today | /interviews/list | Week | admin | OK |  |
| today | /interviews/list | Views | admin | OK | menu: 0 options |
| today | /interviews/list | Columns | admin | skipped | not on the page after reload |
| today | /interviews/list | Refresh | admin | skipped | not on the page after reload |
| today | /interviews/list | Book an interview | admin | skipped | not on the page after reload |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | admin | OK |  |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | admin | OK |  |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | admin | OK |  |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | admin | OK |  |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | admin | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | admin | OK |  |
| today | /interviews/availability | Save | admin | OK |  |
| today | /interviews/interviewers | Availability | admin | OK |  |
| today | /interviews/interviewers | Pools | admin | OK | /interviews/interviewers?tab=pools |
| today | /interviews/interviewers | Edit | admin | OK | opened dialog: Availability of E2E Hiring Manager |
| today | /interviews/interviewers | Edit | admin | OK | opened dialog: Availability of E2E Interviewer |
| today | /interviews/interviewers | Edit | admin | OK | opened dialog: Availability of E2E Recruiter |
| today | /interviews/interviewers | Edit | admin | OK | opened dialog: Availability of Sandbox Interviewer |
| today | /interviews/interviewers | Edit | admin | OK | opened dialog: Availability of sandbox.admin@example.com |
| today | /approvals | Show me how | recruiter | OK | opened dialog: How this page works |
| today | /approvals | Refresh | recruiter | OK |  |
| today | /approvals | Open | recruiter | OK | /interviews/interviewers |
| today | /approvals | Open | recruiter | OK | /interviews/interviewers |
| today | /approvals | Open | recruiter | OK | /interviews/interviewers |
| today | /approvals | Open | recruiter | OK | /interviews/interviewers |
| today | /interviews/dashboard | Show me how | recruiter | OK | opened dialog: How this page works |
| today | /interviews/dashboard | Refresh | recruiter | OK |  |
| today | /interviews/dashboard | Open this week's calendar | recruiter | OK | /interviews/list?view=week |
| today | /interviews/dashboard | Last month | recruiter | skipped | not on the page after reload |
| today | /interviews/dashboard | 0 Interviews booked this month, 0% vs November 2026 | recruiter | OK | /interviews/list?view=week |
| today | /interviews/dashboard | 0 Interviews coming up | recruiter | OK | /interviews/list?status=upcoming |
| today | /interviews/dashboard | 0 Interviews done, 0% vs November 2026 | recruiter | OK | /interviews/list |
| today | /interviews/dashboard | 0 Candidates passed, 0% vs November 2026 | recruiter | OK | /interviews/list?status=selected |
| today | /interviews/dashboard | 0 Candidates not passed, 0% vs November 2026 | recruiter | OK | /interviews/list?status=rejected |
| today | /interviews/dashboard | Go to the interview list | recruiter | OK | /interviews/list |
| today | /interviews/list | Show me how | recruiter | OK | opened dialog: How this page works |
| today | /interviews/list | Book an interview | recruiter | OK | opened dialog: Book an interview |
| today | /interviews/list | ​ | recruiter | skipped | not on the page after reload |
| today | /interviews/list | ​ | recruiter | skipped | not on the page after reload |
| today | /interviews/list | ​ | recruiter | skipped | not on the page after reload |
| today | /interviews/list | ​ | recruiter | skipped | not on the page after reload |
| today | /interviews/list | Table | recruiter | OK |  |
| today | /interviews/list | Week | recruiter | OK |  |
| today | /interviews/list | Views | recruiter | OK | menu: 0 options |
| today | /interviews/list | Columns | recruiter | skipped | not on the page after reload |
| today | /interviews/list | Refresh | recruiter | skipped | not on the page after reload |
| today | /interviews/list | Book an interview | recruiter | skipped | not on the page after reload |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | recruiter | OK |  |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | recruiter | OK |  |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | recruiter | OK |  |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | recruiter | OK |  |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | recruiter | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | recruiter | OK |  |
| today | /interviews/availability | Save | recruiter | OK |  |
| today | /interviews/interviewers | Availability | recruiter | OK |  |
| today | /interviews/interviewers | Pools | recruiter | OK | /interviews/interviewers?tab=pools |
| today | /interviews/interviewers | Edit | recruiter | OK | opened dialog: Availability of E2E Hiring Manager |
| today | /interviews/interviewers | Edit | recruiter | OK | opened dialog: Availability of E2E Interviewer |
| today | /interviews/interviewers | Edit | recruiter | OK | opened dialog: Availability of E2E Recruiter |
| today | /interviews/interviewers | Edit | recruiter | OK | opened dialog: Availability of Sandbox Interviewer |
| today | /interviews/interviewers | Edit | recruiter | OK | opened dialog: Availability of sandbox.admin@example.com |
| today | /approvals | Show me how | hiring_manager | OK | opened dialog: How this page works |
| today | /approvals | Refresh | hiring_manager | OK |  |
| today | /interviews/dashboard | Show me how | hiring_manager | OK | opened dialog: How this page works |
| today | /interviews/dashboard | Refresh | hiring_manager | OK |  |
| today | /interviews/dashboard | Open this week's calendar | hiring_manager | OK | /interviews/list?view=week |
| today | /interviews/dashboard | Last month | hiring_manager | skipped | not on the page after reload |
| today | /interviews/dashboard | 0 Interviews booked this month, 0% vs November 2026 | hiring_manager | OK | /interviews/list?view=week |
| today | /interviews/dashboard | 0 Interviews coming up | hiring_manager | OK | /interviews/list?status=upcoming |
| today | /interviews/dashboard | 0 Interviews done, 0% vs November 2026 | hiring_manager | OK | /interviews/list |
| today | /interviews/dashboard | 0 Candidates passed, 0% vs November 2026 | hiring_manager | OK | /interviews/list?status=selected |
| today | /interviews/dashboard | 0 Candidates not passed, 0% vs November 2026 | hiring_manager | OK | /interviews/list?status=rejected |
| today | /interviews/dashboard | Go to the interview list | hiring_manager | OK | /interviews/list |
| today | /interviews/list | Show me how | hiring_manager | OK | opened dialog: How this page works |
| today | /interviews/list | Book an interview | hiring_manager | OK | opened dialog: Book an interview |
| today | /interviews/list | ​ | hiring_manager | skipped | not on the page after reload |
| today | /interviews/list | ​ | hiring_manager | skipped | not on the page after reload |
| today | /interviews/list | ​ | hiring_manager | skipped | not on the page after reload |
| today | /interviews/list | ​ | hiring_manager | skipped | not on the page after reload |
| today | /interviews/list | Table | hiring_manager | OK |  |
| today | /interviews/list | Week | hiring_manager | OK |  |
| today | /interviews/list | Views | hiring_manager | OK | menu: 0 options |
| today | /interviews/list | Columns | hiring_manager | skipped | not on the page after reload |
| today | /interviews/list | Refresh | hiring_manager | skipped | not on the page after reload |
| today | /interviews/list | Book an interview | hiring_manager | skipped | not on the page after reload |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | hiring_manager | OK |  |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | hiring_manager | OK |  |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | hiring_manager | OK |  |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | hiring_manager | OK |  |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | hiring_manager | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | hiring_manager | OK |  |
| today | /interviews/availability | Save | hiring_manager | OK |  |
| today | /interviews/interviewers | Availability | hiring_manager | OK |  |
| today | /interviews/interviewers | Pools | hiring_manager | OK | /interviews/interviewers?tab=pools |
| today | /approvals | Show me how | interviewer | OK | opened dialog: How this page works |
| today | /approvals | Refresh | interviewer | OK |  |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | interviewer | OK |  |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | interviewer | OK |  |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | interviewer | OK |  |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | interviewer | OK |  |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | interviewer | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | interviewer | OK |  |
| today | /interviews/availability | Save | interviewer | OK |  |
| today | /approvals | Show me how | employee | OK | opened dialog: How this page works |
| today | /approvals | Refresh | employee | OK |  |
| today | /approvals | Open | employee | OK | /interviews/interviewers |
| today | /approvals | Open | employee | OK | /interviews/interviewers |
| today | /approvals | Open | employee | OK | /interviews/interviewers |
| today | /approvals | Open | employee | OK | /interviews/interviewers |
| today | /interviews/dashboard | Show me how | employee | OK | opened dialog: How this page works |
| today | /interviews/dashboard | Refresh | employee | OK |  |
| today | /interviews/dashboard | Open this week's calendar | employee | OK | /interviews/list?view=week |
| today | /interviews/dashboard | Last month | employee | skipped | not on the page after reload |
| today | /interviews/dashboard | 0 Interviews booked this month, 0% vs November 2026 | employee | OK | /interviews/list?view=week |
| today | /interviews/dashboard | 0 Interviews coming up | employee | OK | /interviews/list?status=upcoming |
| today | /interviews/dashboard | 0 Interviews done, 0% vs November 2026 | employee | OK | /interviews/list |
| today | /interviews/dashboard | 0 Candidates passed, 0% vs November 2026 | employee | OK | /interviews/list?status=selected |
| today | /interviews/dashboard | 0 Candidates not passed, 0% vs November 2026 | employee | OK | /interviews/list?status=rejected |
| today | /interviews/dashboard | Go to the interview list | employee | OK | /interviews/list |
| today | /interviews/list | Show me how | employee | OK | opened dialog: How this page works |
| today | /interviews/list | Book an interview | employee | OK | opened dialog: Book an interview |
| today | /interviews/list | ​ | employee | skipped | not on the page after reload |
| today | /interviews/list | ​ | employee | skipped | not on the page after reload |
| today | /interviews/list | ​ | employee | skipped | not on the page after reload |
| today | /interviews/list | ​ | employee | skipped | not on the page after reload |
| today | /interviews/list | Table | employee | OK |  |
| today | /interviews/list | Week | employee | OK |  |
| today | /interviews/list | Views | employee | OK | menu: 0 options |
| today | /interviews/list | Columns | employee | skipped | not on the page after reload |
| today | /interviews/list | Refresh | employee | skipped | not on the page after reload |
| today | /interviews/list | Book an interview | employee | skipped | not on the page after reload |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | employee | OK |  |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | employee | OK |  |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | employee | OK |  |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | employee | OK |  |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Remove these hours | employee | skipped | changes data - not clicked on the crawl |
| today | /interviews/availability | Add hours | employee | OK |  |
| today | /interviews/availability | Save | employee | OK |  |
| today | /interviews/interviewers | Availability | employee | OK |  |
| today | /interviews/interviewers | Pools | employee | OK | /interviews/interviewers?tab=pools |
| today | /interviews/interviewers | Edit | employee | OK | opened dialog: Availability of E2E Hiring Manager |
| today | /interviews/interviewers | Edit | employee | OK | opened dialog: Availability of E2E Interviewer |
| today | /interviews/interviewers | Edit | employee | OK | opened dialog: Availability of E2E Recruiter |
| today | /interviews/interviewers | Edit | employee | OK | opened dialog: Availability of Sandbox Interviewer |
| today | /interviews/interviewers | Edit | employee | OK | opened dialog: Availability of sandbox.admin@example.com |
| hiring | /jobs | Show me how | admin | OK | opened dialog: How this page works |
| hiring | /jobs | Start from a template | admin | OK | opened dialog: Start from a template |
| hiring | /jobs | ＋ New job | admin | OK | opened dialog: New job |
| hiring | /jobs | vs last month | admin | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? People still to hire across all open jobs. | admin | skipped | changes data - not clicked on the crawl |
| hiring | /jobs | What does this mean? Average number of days from a candidate applying to joining | admin | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? Live jobs with no new applicants for a week, or candidates  | admin | skipped | not on the page after reload |
| hiring | /jobs | 1 need attention | admin | OK |  |
| hiring | /jobs | 1 no applicants 7 days | admin | OK |  |
| hiring | /jobs | Show fewer | admin | OK |  |
| hiring | /jobs | JOB | admin | skipped | not on the page after reload |
| hiring | /jobs | DAYS | admin | skipped | not on the page after reload |
| hiring | /jobs | APPLICANTS | admin | skipped | not on the page after reload |
| hiring | /jobs | JOB HEALTH | admin | skipped | not on the page after reload |
| hiring | /jobs | Open job | admin | skipped | not on the page after reload |
| hiring | /jobs | All (2) | admin | OK |  |
| hiring | /jobs | Open (1) | admin | OK |  |
| hiring | /jobs | Drafts (1) | admin | OK |  |
| hiring | /jobs | On hold (0) | admin | OK |  |
| hiring | /jobs | Closed (0) | admin | OK |  |
| hiring | /jobs | Filters | admin | OK |  |
| hiring | /jobs | Download full details | admin | skipped | not on the page after reload |
| hiring | /jobs | Views | admin | skipped | not on the page after reload |
| hiring | /jobs | Columns | admin | skipped | not on the page after reload |
| hiring | /jobs | Export | admin | skipped | not on the page after reload |
| hiring | /jobs | Refresh | admin | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? A job closes by itself when every opening is filled or when | admin | skipped | not on the page after reload |
| hiring | /jobs | Sandbox Backend Developer | admin | skipped | not on the page after reload |
| hiring | /jobs | View details | admin | skipped | not on the page after reload |
| hiring | /jobs | Edit | admin | skipped | not on the page after reload |
| hiring | /jobs | More actions for Sandbox Backend Developer | admin | skipped | not on the page after reload |
| hiring | /jobs | Sandbox Python Developer | admin | skipped | not on the page after reload |
| hiring | /jobs | View details | admin | skipped | not on the page after reload |
| hiring | /jobs | Edit | admin | skipped | not on the page after reload |
| hiring | /jobs | More actions for Sandbox Python Developer | admin | skipped | not on the page after reload |
| hiring | /jobs | 25 | admin | skipped | not on the page after reload |
| hiring | /jobs | page 1 | admin | skipped | not on the page after reload |
| hiring | /jobs | All Departments | admin | skipped | not on the page after reload |
| hiring | /jobs | All locations | admin | skipped | not on the page after reload |
| hiring | /jobs | 1 | admin | skipped | not on the page after reload |
| hiring | /jobs | Zoom in | admin | skipped | not on the page after reload |
| hiring | /jobs | Zoom out | admin | skipped | not on the page after reload |
| hiring | /jobs | Leaflet | admin | skipped | not on the page after reload |
| hiring | /jobs | This month | admin | skipped | not on the page after reload |
| hiring | /candidates/dashboard | Show me how | admin | OK | opened dialog: How this page works |
| hiring | /candidates/dashboard | Import candidates | admin | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/dashboard | Refresh | admin | OK |  |
| hiring | /candidates/dashboard | Add a candidate | admin | OK | opened dialog: Upload Resume |
| hiring | /candidates/dashboard | Last month | admin | skipped | not on the page after reload |
| hiring | /candidates/dashboard | 1 Candidates in total, 0% vs November 2026 | admin | OK | /candidates/list |
| hiring | /candidates/dashboard | See all skills | admin | OK | opened dialog: All Skills |
| hiring | /candidates/dashboard | What does this mean? How many scored candidates fall in each Match score band. H | admin | skipped | not on the page after reload |
| hiring | /candidates/dashboard | What does this mean? Which places can send candidates to you today, and when the | admin | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/list | Show me how | admin | OK | opened dialog: How this page works |
| hiring | /candidates/list | Table | admin | OK |  |
| hiring | /candidates/list | Board | admin | OK |  |
| hiring | /candidates/list | Upload a resume | admin | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/list | Download all matching | admin | OK |  |
| hiring | /candidates/list | ​ | admin | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | admin | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | admin | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | admin | skipped | not on the page after reload |
| hiring | /candidates/list | Open | admin | OK |  |
| hiring | /candidates/list | Views | admin | OK | menu: 0 options |
| hiring | /candidates/list | Columns | admin | skipped | not on the page after reload |
| hiring | /candidates/list | Export | admin | skipped | not on the page after reload |
| hiring | /candidates/list | Refresh | admin | skipped | not on the page after reload |
| hiring | /candidates/list | Kiran Das | admin | skipped | not on the page after reload |
| hiring | /candidates/list | Download Kiran Das's resume | admin | skipped | not on the page after reload |
| hiring | /candidates/list | Open Kiran Das's profile | admin | skipped | not on the page after reload |
| hiring | /candidates/list | Edit contact details for Kiran Das | admin | skipped | not on the page after reload |
| hiring | /candidates/list | 25 | admin | skipped | not on the page after reload |
| hiring | /candidates/list | page 1 | admin | skipped | not on the page after reload |
| hiring | /candidates/import | Show me how | admin | OK | opened dialog: How this page works |
| hiring | /candidates/import | See all candidates | admin | OK | /candidates/list |
| hiring | /candidates/import | Career Portal Connected | admin | OK |  |
| hiring | /candidates/import | Local Import Connected | admin | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/import | LinkedIn Complete setup | admin | OK |  |
| hiring | /candidates/import | Naukri Complete setup | admin | OK |  |
| hiring | /candidates/import | Indeed Complete setup | admin | OK |  |
| hiring | /candidates/import | Monster Complete setup | admin | OK |  |
| hiring | /candidates/import | Shine Complete setup | admin | OK |  |
| hiring | /candidates/import | Cancel | admin | OK | /candidates/list |
| hiring | /candidates/import | Next | admin | OK |  |
| hiring | /hr-inbox | Show me how | admin | OK | opened dialog: How this page works |
| hiring | /hr-inbox | Export | admin | OK |  |
| hiring | /hr-inbox | Needs action (0) | admin | OK |  |
| hiring | /hr-inbox | Linked to a candidate (0) | admin | OK |  |
| hiring | /hr-inbox | Closed (0) | admin | OK |  |
| hiring | /hr-inbox | Connect mailbox | admin | OK | /settings/communication/mailboxes |
| hiring | /agencies | Sample import file | admin | skipped | changes data - not clicked on the crawl |
| hiring | /agencies | Import from Excel | admin | skipped | changes data - not clicked on the crawl |
| hiring | /agencies | Add an agency | admin | OK | opened dialog: Add an agency |
| hiring | /agencies | All | admin | OK |  |
| hiring | /agencies | Recruitment | admin | OK |  |
| hiring | /agencies | BGV | admin | OK |  |
| hiring | /agencies | Active | admin | skipped | not on the page after reload |
| hiring | /agencies | Add an agency | admin | OK | opened dialog: Add an agency |
| hiring | /screening/list | Show me how | admin | OK | opened dialog: How this page works |
| hiring | /screening/list | Export 1 candidate | admin | OK |  |
| hiring | /screening/list | Open scoring rules | admin | OK | /settings/hiring/scoring |
| hiring | /screening/list | Highest Match score first | admin | skipped | not on the page after reload |
| hiring | /screening/list | ​ | admin | skipped | not on the page after reload |
| hiring | /screening/list | ​ | admin | skipped | not on the page after reload |
| hiring | /screening/list | ​ | admin | skipped | not on the page after reload |
| hiring | /screening/list | ​ | admin | skipped | not on the page after reload |
| hiring | /screening/list | Open | admin | OK |  |
| hiring | /screening/list | Views | admin | OK | menu: 0 options |
| hiring | /screening/list | Columns | admin | skipped | not on the page after reload |
| hiring | /screening/list | Export | admin | skipped | not on the page after reload |
| hiring | /screening/list | Refresh | admin | skipped | not on the page after reload |
| hiring | /screening/list | More actions for Kiran Das | admin | skipped | not on the page after reload |
| hiring | /screening/list | 25 | admin | skipped | not on the page after reload |
| hiring | /screening/list | page 1 | admin | skipped | not on the page after reload |
| hiring | /shortlisting/dashboard | Show me how | admin | OK | opened dialog: How this page works |
| hiring | /shortlisting/dashboard | Refresh | admin | OK |  |
| hiring | /shortlisting/dashboard | Review waiting candidates | admin | OK | /shortlisting/list?shortlist_status=under_review |
| hiring | /shortlisting/dashboard | Last month | admin | skipped | not on the page after reload |
| hiring | /shortlisting/dashboard | 0 Candidates at shortlisting | admin | OK | /shortlisting/list |
| hiring | /shortlisting/list | Show me how | admin | OK | opened dialog: How this page works |
| hiring | /shortlisting/list | ​ | admin | skipped | not on the page after reload |
| hiring | /shortlisting/list | Refresh | admin | OK |  |
| hiring | /shortlisting/list | ​ | admin | skipped | not on the page after reload |
| hiring | /shortlisting/list | ​ | admin | skipped | not on the page after reload |
| hiring | /shortlisting/list | Open | admin | OK |  |
| hiring | /shortlisting/list | Saved filters | admin | OK | menu: 0 options |
| hiring | /shortlisting/list | Suggested by AI (0) | admin | OK |  |
| hiring | /shortlisting/list | Needs a look (0) | admin | OK | /shortlisting/list?tab=needs_look |
| hiring | /shortlisting/list | Shortlisted (1) | admin | skipped | not on the page after reload |
| hiring | /shortlisting/list | Rejected (0) | admin | OK | /shortlisting/list?tab=rejected |
| hiring | /shortlisting/list | Go to Screening | admin | skipped | not on the page after reload |
| hiring | /jobs | Show me how | recruiter | OK | opened dialog: How this page works |
| hiring | /jobs | Start from a template | recruiter | OK | opened dialog: Start from a template |
| hiring | /jobs | ＋ New job | recruiter | OK | opened dialog: New job |
| hiring | /jobs | vs last month | recruiter | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? People still to hire across all open jobs. | recruiter | skipped | changes data - not clicked on the crawl |
| hiring | /jobs | What does this mean? Average number of days from a candidate applying to joining | recruiter | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? Live jobs with no new applicants for a week, or candidates  | recruiter | skipped | not on the page after reload |
| hiring | /jobs | 1 need attention | recruiter | OK |  |
| hiring | /jobs | 1 no applicants 7 days | recruiter | OK |  |
| hiring | /jobs | Show fewer | recruiter | OK |  |
| hiring | /jobs | JOB | recruiter | skipped | not on the page after reload |
| hiring | /jobs | DAYS | recruiter | skipped | not on the page after reload |
| hiring | /jobs | APPLICANTS | recruiter | skipped | not on the page after reload |
| hiring | /jobs | JOB HEALTH | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Open job | recruiter | skipped | not on the page after reload |
| hiring | /jobs | All (2) | recruiter | OK |  |
| hiring | /jobs | Open (1) | recruiter | OK |  |
| hiring | /jobs | Drafts (1) | recruiter | OK |  |
| hiring | /jobs | On hold (0) | recruiter | OK |  |
| hiring | /jobs | Closed (0) | recruiter | OK |  |
| hiring | /jobs | Filters | recruiter | OK |  |
| hiring | /jobs | Download full details | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Views | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Columns | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Export | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Refresh | recruiter | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? A job closes by itself when every opening is filled or when | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Sandbox Backend Developer | recruiter | skipped | not on the page after reload |
| hiring | /jobs | View details | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Edit | recruiter | skipped | not on the page after reload |
| hiring | /jobs | More actions for Sandbox Backend Developer | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Sandbox Python Developer | recruiter | skipped | not on the page after reload |
| hiring | /jobs | View details | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Edit | recruiter | skipped | not on the page after reload |
| hiring | /jobs | More actions for Sandbox Python Developer | recruiter | skipped | not on the page after reload |
| hiring | /jobs | 25 | recruiter | skipped | not on the page after reload |
| hiring | /jobs | page 1 | recruiter | skipped | not on the page after reload |
| hiring | /jobs | All Departments | recruiter | skipped | not on the page after reload |
| hiring | /jobs | All locations | recruiter | skipped | not on the page after reload |
| hiring | /jobs | 1 | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Zoom in | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Zoom out | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Leaflet | recruiter | skipped | not on the page after reload |
| hiring | /jobs | This month | recruiter | skipped | not on the page after reload |
| hiring | /candidates/dashboard | Show me how | recruiter | OK | opened dialog: How this page works |
| hiring | /candidates/dashboard | Import candidates | recruiter | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/dashboard | Refresh | recruiter | OK |  |
| hiring | /candidates/dashboard | Add a candidate | recruiter | OK | opened dialog: Upload Resume |
| hiring | /candidates/dashboard | Last month | recruiter | skipped | not on the page after reload |
| hiring | /candidates/dashboard | 1 Candidates in total, 0% vs November 2026 | recruiter | OK | /candidates/list |
| hiring | /candidates/dashboard | See all skills | recruiter | OK | opened dialog: All Skills |
| hiring | /candidates/dashboard | What does this mean? How many scored candidates fall in each Match score band. H | recruiter | skipped | not on the page after reload |
| hiring | /candidates/dashboard | What does this mean? Which places can send candidates to you today, and when the | recruiter | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/list | Show me how | recruiter | OK | opened dialog: How this page works |
| hiring | /candidates/list | Table | recruiter | OK |  |
| hiring | /candidates/list | Board | recruiter | OK |  |
| hiring | /candidates/list | Upload a resume | recruiter | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/list | Download all matching | recruiter | OK |  |
| hiring | /candidates/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | Open | recruiter | OK |  |
| hiring | /candidates/list | Views | recruiter | OK | menu: 0 options |
| hiring | /candidates/list | Columns | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | Export | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | Refresh | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | Kiran Das | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | Download Kiran Das's resume | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | Open Kiran Das's profile | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | Edit contact details for Kiran Das | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | 25 | recruiter | skipped | not on the page after reload |
| hiring | /candidates/list | page 1 | recruiter | skipped | not on the page after reload |
| hiring | /candidates/import | Show me how | recruiter | OK | opened dialog: How this page works |
| hiring | /candidates/import | See all candidates | recruiter | OK | /candidates/list |
| hiring | /candidates/import | Career Portal Connected | recruiter | OK |  |
| hiring | /candidates/import | Local Import Connected | recruiter | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/import | LinkedIn Complete setup | recruiter | OK |  |
| hiring | /candidates/import | Naukri Complete setup | recruiter | OK |  |
| hiring | /candidates/import | Indeed Complete setup | recruiter | OK |  |
| hiring | /candidates/import | Monster Complete setup | recruiter | OK |  |
| hiring | /candidates/import | Shine Complete setup | recruiter | OK |  |
| hiring | /candidates/import | Cancel | recruiter | OK | /candidates/list |
| hiring | /candidates/import | Next | recruiter | OK |  |
| hiring | /hr-inbox | Show me how | recruiter | OK | opened dialog: How this page works |
| hiring | /hr-inbox | Export | recruiter | OK |  |
| hiring | /hr-inbox | Needs action (0) | recruiter | OK |  |
| hiring | /hr-inbox | Linked to a candidate (0) | recruiter | OK |  |
| hiring | /hr-inbox | Closed (0) | recruiter | OK |  |
| hiring | /hr-inbox | Connect mailbox | recruiter | OK | /settings/communication/mailboxes |
| hiring | /agencies | Sample import file | recruiter | skipped | changes data - not clicked on the crawl |
| hiring | /agencies | Import from Excel | recruiter | skipped | changes data - not clicked on the crawl |
| hiring | /agencies | Add an agency | recruiter | OK | opened dialog: Add an agency |
| hiring | /agencies | All | recruiter | OK |  |
| hiring | /agencies | Recruitment | recruiter | OK |  |
| hiring | /agencies | BGV | recruiter | OK |  |
| hiring | /agencies | Active | recruiter | skipped | not on the page after reload |
| hiring | /agencies | Add an agency | recruiter | OK | opened dialog: Add an agency |
| hiring | /screening/list | Show me how | recruiter | OK | opened dialog: How this page works |
| hiring | /screening/list | Export 1 candidate | recruiter | OK |  |
| hiring | /screening/list | Open scoring rules | recruiter | OK | /settings/hiring/scoring |
| hiring | /screening/list | Highest Match score first | recruiter | skipped | not on the page after reload |
| hiring | /screening/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /screening/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /screening/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /screening/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /screening/list | Open | recruiter | OK |  |
| hiring | /screening/list | Views | recruiter | OK | menu: 0 options |
| hiring | /screening/list | Columns | recruiter | skipped | not on the page after reload |
| hiring | /screening/list | Export | recruiter | skipped | not on the page after reload |
| hiring | /screening/list | Refresh | recruiter | skipped | not on the page after reload |
| hiring | /screening/list | More actions for Kiran Das | recruiter | skipped | not on the page after reload |
| hiring | /screening/list | 25 | recruiter | skipped | not on the page after reload |
| hiring | /screening/list | page 1 | recruiter | skipped | not on the page after reload |
| hiring | /shortlisting/dashboard | Show me how | recruiter | OK | opened dialog: How this page works |
| hiring | /shortlisting/dashboard | Refresh | recruiter | OK |  |
| hiring | /shortlisting/dashboard | Review waiting candidates | recruiter | OK | /shortlisting/list?shortlist_status=under_review |
| hiring | /shortlisting/dashboard | Last month | recruiter | skipped | not on the page after reload |
| hiring | /shortlisting/dashboard | 0 Candidates at shortlisting | recruiter | OK | /shortlisting/list |
| hiring | /shortlisting/list | Show me how | recruiter | OK | opened dialog: How this page works |
| hiring | /shortlisting/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /shortlisting/list | Refresh | recruiter | OK |  |
| hiring | /shortlisting/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /shortlisting/list | ​ | recruiter | skipped | not on the page after reload |
| hiring | /shortlisting/list | Open | recruiter | OK |  |
| hiring | /shortlisting/list | Saved filters | recruiter | OK | menu: 0 options |
| hiring | /shortlisting/list | Suggested by AI (0) | recruiter | OK |  |
| hiring | /shortlisting/list | Needs a look (0) | recruiter | OK | /shortlisting/list?tab=needs_look |
| hiring | /shortlisting/list | Shortlisted (1) | recruiter | skipped | not on the page after reload |
| hiring | /shortlisting/list | Rejected (0) | recruiter | OK | /shortlisting/list?tab=rejected |
| hiring | /shortlisting/list | Go to Screening | recruiter | skipped | not on the page after reload |
| hiring | /jobs | Show me how | hiring_manager | OK | opened dialog: How this page works |
| hiring | /jobs | vs last month | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? People still to hire across all open jobs. | hiring_manager | skipped | changes data - not clicked on the crawl |
| hiring | /jobs | What does this mean? Average number of days from a candidate applying to joining | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? Live jobs with no new applicants for a week, or candidates  | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | 1 need attention | hiring_manager | OK |  |
| hiring | /jobs | 1 no applicants 7 days | hiring_manager | OK |  |
| hiring | /jobs | Show fewer | hiring_manager | OK |  |
| hiring | /jobs | JOB | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | DAYS | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | APPLICANTS | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | JOB HEALTH | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Open job | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | All (2) | hiring_manager | OK |  |
| hiring | /jobs | Open (1) | hiring_manager | OK |  |
| hiring | /jobs | Drafts (1) | hiring_manager | OK |  |
| hiring | /jobs | On hold (0) | hiring_manager | OK |  |
| hiring | /jobs | Closed (0) | hiring_manager | OK |  |
| hiring | /jobs | Filters | hiring_manager | OK |  |
| hiring | /jobs | Download full details | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Views | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Columns | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Export | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Refresh | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? A job closes by itself when every opening is filled or when | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Sandbox Backend Developer | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | View details | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Sandbox Python Developer | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | View details | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | 25 | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | page 1 | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | All Departments | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | All locations | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | 1 | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Zoom in | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Zoom out | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Leaflet | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | This month | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/dashboard | Show me how | hiring_manager | OK | opened dialog: How this page works |
| hiring | /candidates/dashboard | Refresh | hiring_manager | OK |  |
| hiring | /candidates/dashboard | Import candidates | hiring_manager | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/dashboard | Last month | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/dashboard | 1 Candidates in total, 0% vs November 2026 | hiring_manager | OK | /candidates/list |
| hiring | /candidates/dashboard | See all skills | hiring_manager | OK | opened dialog: All Skills |
| hiring | /candidates/dashboard | What does this mean? How many scored candidates fall in each Match score band. H | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/dashboard | What does this mean? Which places can send candidates to you today, and when the | hiring_manager | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/list | Show me how | hiring_manager | OK | opened dialog: How this page works |
| hiring | /candidates/list | Table | hiring_manager | OK |  |
| hiring | /candidates/list | Board | hiring_manager | OK |  |
| hiring | /candidates/list | Download all matching | hiring_manager | OK |  |
| hiring | /candidates/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | Open | hiring_manager | OK |  |
| hiring | /candidates/list | Views | hiring_manager | OK | menu: 0 options |
| hiring | /candidates/list | Columns | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | Export | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | Refresh | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | Kiran Das | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | Download Kiran Das's resume | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | Open Kiran Das's profile | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | 25 | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/list | page 1 | hiring_manager | skipped | not on the page after reload |
| hiring | /candidates/import | Show me how | hiring_manager | OK | opened dialog: How this page works |
| hiring | /candidates/import | See all candidates | hiring_manager | OK | /candidates/list |
| hiring | /candidates/import | Career Portal Connected | hiring_manager | OK |  |
| hiring | /candidates/import | Local Import Connected | hiring_manager | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/import | LinkedIn Complete setup | hiring_manager | OK |  |
| hiring | /candidates/import | Naukri Complete setup | hiring_manager | OK |  |
| hiring | /candidates/import | Indeed Complete setup | hiring_manager | OK |  |
| hiring | /candidates/import | Monster Complete setup | hiring_manager | OK |  |
| hiring | /candidates/import | Shine Complete setup | hiring_manager | OK |  |
| hiring | /candidates/import | Cancel | hiring_manager | OK | /candidates/list |
| hiring | /candidates/import | Next | hiring_manager | OK |  |
| hiring | /hr-inbox | Show me how | hiring_manager | OK | opened dialog: How this page works |
| hiring | /hr-inbox | Export | hiring_manager | OK |  |
| hiring | /hr-inbox | Needs action (0) | hiring_manager | OK |  |
| hiring | /hr-inbox | Linked to a candidate (0) | hiring_manager | OK |  |
| hiring | /hr-inbox | Closed (0) | hiring_manager | OK |  |
| hiring | /hr-inbox | Connect mailbox | hiring_manager | OK | /settings/communication/mailboxes |
| hiring | /agencies | All | hiring_manager | OK |  |
| hiring | /agencies | Recruitment | hiring_manager | OK |  |
| hiring | /agencies | BGV | hiring_manager | OK |  |
| hiring | /agencies | Active | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | Show me how | hiring_manager | OK | opened dialog: How this page works |
| hiring | /screening/list | Export 1 candidate | hiring_manager | OK |  |
| hiring | /screening/list | Open scoring rules | hiring_manager | OK | /settings/hiring/scoring |
| hiring | /screening/list | Highest Match score first | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | Open | hiring_manager | OK |  |
| hiring | /screening/list | Views | hiring_manager | OK | menu: 0 options |
| hiring | /screening/list | Columns | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | Export | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | Refresh | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | More actions for Kiran Das | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | 25 | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/list | page 1 | hiring_manager | skipped | not on the page after reload |
| hiring | /shortlisting/dashboard | Show me how | hiring_manager | OK | opened dialog: How this page works |
| hiring | /shortlisting/dashboard | Refresh | hiring_manager | OK |  |
| hiring | /shortlisting/dashboard | Review waiting candidates | hiring_manager | OK | /shortlisting/list?shortlist_status=under_review |
| hiring | /shortlisting/dashboard | Last month | hiring_manager | skipped | not on the page after reload |
| hiring | /shortlisting/dashboard | 0 Candidates at shortlisting | hiring_manager | OK | /shortlisting/list |
| hiring | /shortlisting/list | Show me how | hiring_manager | OK | opened dialog: How this page works |
| hiring | /shortlisting/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /shortlisting/list | Refresh | hiring_manager | OK |  |
| hiring | /shortlisting/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /shortlisting/list | ​ | hiring_manager | skipped | not on the page after reload |
| hiring | /shortlisting/list | Open | hiring_manager | OK |  |
| hiring | /shortlisting/list | Saved filters | hiring_manager | OK | menu: 0 options |
| hiring | /shortlisting/list | Suggested by AI (0) | hiring_manager | OK |  |
| hiring | /shortlisting/list | Needs a look (0) | hiring_manager | OK | /shortlisting/list?tab=needs_look |
| hiring | /shortlisting/list | Shortlisted (1) | hiring_manager | skipped | not on the page after reload |
| hiring | /shortlisting/list | Rejected (0) | hiring_manager | OK | /shortlisting/list?tab=rejected |
| hiring | /shortlisting/list | Go to Screening | hiring_manager | skipped | not on the page after reload |
| hiring | /jobs | Show me how | employee | OK | opened dialog: How this page works |
| hiring | /jobs | Start from a template | employee | OK | opened dialog: Start from a template |
| hiring | /jobs | ＋ New job | employee | OK | opened dialog: New job |
| hiring | /jobs | vs last month | employee | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? People still to hire across all open jobs. | employee | skipped | changes data - not clicked on the crawl |
| hiring | /jobs | What does this mean? Average number of days from a candidate applying to joining | employee | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? Live jobs with no new applicants for a week, or candidates  | employee | skipped | not on the page after reload |
| hiring | /jobs | 1 need attention | employee | OK |  |
| hiring | /jobs | 1 no applicants 7 days | employee | OK |  |
| hiring | /jobs | Show fewer | employee | OK |  |
| hiring | /jobs | JOB | employee | skipped | not on the page after reload |
| hiring | /jobs | DAYS | employee | skipped | not on the page after reload |
| hiring | /jobs | APPLICANTS | employee | skipped | not on the page after reload |
| hiring | /jobs | JOB HEALTH | employee | skipped | not on the page after reload |
| hiring | /jobs | Open job | employee | skipped | not on the page after reload |
| hiring | /jobs | All (2) | employee | OK |  |
| hiring | /jobs | Open (1) | employee | OK |  |
| hiring | /jobs | Drafts (1) | employee | OK |  |
| hiring | /jobs | On hold (0) | employee | OK |  |
| hiring | /jobs | Closed (0) | employee | OK |  |
| hiring | /jobs | Filters | employee | OK |  |
| hiring | /jobs | Download full details | employee | skipped | not on the page after reload |
| hiring | /jobs | Views | employee | skipped | not on the page after reload |
| hiring | /jobs | Columns | employee | skipped | not on the page after reload |
| hiring | /jobs | Export | employee | skipped | not on the page after reload |
| hiring | /jobs | Refresh | employee | skipped | not on the page after reload |
| hiring | /jobs | What does this mean? A job closes by itself when every opening is filled or when | employee | skipped | not on the page after reload |
| hiring | /jobs | Sandbox Backend Developer | employee | skipped | not on the page after reload |
| hiring | /jobs | View details | employee | skipped | not on the page after reload |
| hiring | /jobs | Edit | employee | skipped | not on the page after reload |
| hiring | /jobs | More actions for Sandbox Backend Developer | employee | skipped | not on the page after reload |
| hiring | /jobs | Sandbox Python Developer | employee | skipped | not on the page after reload |
| hiring | /jobs | View details | employee | skipped | not on the page after reload |
| hiring | /jobs | Edit | employee | skipped | not on the page after reload |
| hiring | /jobs | More actions for Sandbox Python Developer | employee | skipped | not on the page after reload |
| hiring | /jobs | 25 | employee | skipped | not on the page after reload |
| hiring | /jobs | page 1 | employee | skipped | not on the page after reload |
| hiring | /jobs | All Departments | employee | skipped | not on the page after reload |
| hiring | /jobs | All locations | employee | skipped | not on the page after reload |
| hiring | /jobs | 1 | employee | skipped | not on the page after reload |
| hiring | /jobs | Zoom in | employee | skipped | not on the page after reload |
| hiring | /jobs | Zoom out | employee | skipped | not on the page after reload |
| hiring | /jobs | Leaflet | employee | skipped | not on the page after reload |
| hiring | /jobs | This month | employee | skipped | not on the page after reload |
| hiring | /candidates/dashboard | Show me how | employee | OK | opened dialog: How this page works |
| hiring | /candidates/dashboard | Import candidates | employee | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/dashboard | Refresh | employee | OK |  |
| hiring | /candidates/dashboard | Add a candidate | employee | OK | opened dialog: Upload Resume |
| hiring | /candidates/dashboard | Last month | employee | skipped | not on the page after reload |
| hiring | /candidates/dashboard | 1 Candidates in total, 0% vs November 2026 | employee | OK | /candidates/list |
| hiring | /candidates/dashboard | See all skills | employee | OK | opened dialog: All Skills |
| hiring | /candidates/dashboard | What does this mean? How many scored candidates fall in each Match score band. H | employee | skipped | not on the page after reload |
| hiring | /candidates/dashboard | What does this mean? Which places can send candidates to you today, and when the | employee | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/list | Show me how | employee | OK | opened dialog: How this page works |
| hiring | /candidates/list | Table | employee | OK |  |
| hiring | /candidates/list | Board | employee | OK |  |
| hiring | /candidates/list | Upload a resume | employee | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/list | Download all matching | employee | OK |  |
| hiring | /candidates/list | ​ | employee | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | employee | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | employee | skipped | not on the page after reload |
| hiring | /candidates/list | ​ | employee | skipped | not on the page after reload |
| hiring | /candidates/list | Open | employee | OK |  |
| hiring | /candidates/list | Views | employee | OK | menu: 0 options |
| hiring | /candidates/list | Columns | employee | skipped | not on the page after reload |
| hiring | /candidates/list | Export | employee | skipped | not on the page after reload |
| hiring | /candidates/list | Refresh | employee | skipped | not on the page after reload |
| hiring | /candidates/list | Kiran Das | employee | skipped | not on the page after reload |
| hiring | /candidates/list | Download Kiran Das's resume | employee | skipped | not on the page after reload |
| hiring | /candidates/list | Open Kiran Das's profile | employee | skipped | not on the page after reload |
| hiring | /candidates/list | Edit contact details for Kiran Das | employee | skipped | not on the page after reload |
| hiring | /candidates/list | 25 | employee | skipped | not on the page after reload |
| hiring | /candidates/list | page 1 | employee | skipped | not on the page after reload |
| hiring | /candidates/import | Show me how | employee | OK | opened dialog: How this page works |
| hiring | /candidates/import | See all candidates | employee | OK | /candidates/list |
| hiring | /candidates/import | Career Portal Connected | employee | OK |  |
| hiring | /candidates/import | Local Import Connected | employee | skipped | changes data - not clicked on the crawl |
| hiring | /candidates/import | LinkedIn Complete setup | employee | OK |  |
| hiring | /candidates/import | Naukri Complete setup | employee | OK |  |
| hiring | /candidates/import | Indeed Complete setup | employee | OK |  |
| hiring | /candidates/import | Monster Complete setup | employee | OK |  |
| hiring | /candidates/import | Shine Complete setup | employee | OK |  |
| hiring | /candidates/import | Cancel | employee | OK | /candidates/list |
| hiring | /candidates/import | Next | employee | OK |  |
| hiring | /hr-inbox | Show me how | employee | OK | opened dialog: How this page works |
| hiring | /hr-inbox | Export | employee | OK |  |
| hiring | /hr-inbox | Needs action (0) | employee | OK |  |
| hiring | /hr-inbox | Linked to a candidate (0) | employee | OK |  |
| hiring | /hr-inbox | Closed (0) | employee | OK |  |
| hiring | /hr-inbox | Connect mailbox | employee | OK | /settings/communication/mailboxes |
| hiring | /agencies | Sample import file | employee | skipped | changes data - not clicked on the crawl |
| hiring | /agencies | Import from Excel | employee | skipped | changes data - not clicked on the crawl |
| hiring | /agencies | Add an agency | employee | OK | opened dialog: Add an agency |
| hiring | /agencies | All | employee | OK |  |
| hiring | /agencies | Recruitment | employee | OK |  |
| hiring | /agencies | BGV | employee | OK |  |
| hiring | /agencies | Active | employee | skipped | not on the page after reload |
| hiring | /agencies | Add an agency | employee | OK | opened dialog: Add an agency |
| hiring | /screening/list | Show me how | employee | OK | opened dialog: How this page works |
| hiring | /screening/list | Export 1 candidate | employee | OK |  |
| hiring | /screening/list | Open scoring rules | employee | OK | /settings/hiring/scoring |
| hiring | /screening/list | Highest Match score first | employee | skipped | not on the page after reload |
| hiring | /screening/list | ​ | employee | skipped | not on the page after reload |
| hiring | /screening/list | ​ | employee | skipped | not on the page after reload |
| hiring | /screening/list | ​ | employee | skipped | not on the page after reload |
| hiring | /screening/list | ​ | employee | skipped | not on the page after reload |
| hiring | /screening/list | Open | employee | OK |  |
| hiring | /screening/list | Views | employee | OK | menu: 0 options |
| hiring | /screening/list | Columns | employee | skipped | not on the page after reload |
| hiring | /screening/list | Export | employee | skipped | not on the page after reload |
| hiring | /screening/list | Refresh | employee | skipped | not on the page after reload |
| hiring | /screening/list | More actions for Kiran Das | employee | skipped | not on the page after reload |
| hiring | /screening/list | 25 | employee | skipped | not on the page after reload |
| hiring | /screening/list | page 1 | employee | skipped | not on the page after reload |
| hiring | /shortlisting/dashboard | Show me how | employee | OK | opened dialog: How this page works |
| hiring | /shortlisting/dashboard | Refresh | employee | OK |  |
| hiring | /shortlisting/dashboard | Review waiting candidates | employee | OK | /shortlisting/list?shortlist_status=under_review |
| hiring | /shortlisting/dashboard | Last month | employee | skipped | not on the page after reload |
| hiring | /shortlisting/dashboard | 0 Candidates at shortlisting | employee | OK | /shortlisting/list |
| hiring | /shortlisting/list | Show me how | employee | OK | opened dialog: How this page works |
| hiring | /shortlisting/list | ​ | employee | skipped | not on the page after reload |
| hiring | /shortlisting/list | Refresh | employee | OK |  |
| hiring | /shortlisting/list | ​ | employee | skipped | not on the page after reload |
| hiring | /shortlisting/list | ​ | employee | skipped | not on the page after reload |
| hiring | /shortlisting/list | Open | employee | OK |  |
| hiring | /shortlisting/list | Saved filters | employee | OK | menu: 0 options |
| hiring | /shortlisting/list | Suggested by AI (0) | employee | OK |  |
| hiring | /shortlisting/list | Needs a look (0) | employee | OK | /shortlisting/list?tab=needs_look |
| hiring | /shortlisting/list | Shortlisted (1) | employee | skipped | not on the page after reload |
| hiring | /shortlisting/list | Rejected (0) | employee | OK | /shortlisting/list?tab=rejected |
| hiring | /shortlisting/list | Go to Screening | employee | skipped | not on the page after reload |
| people | /employees | Show me how | admin | OK | opened dialog: How this page works |
| people | /employees | ​ | admin | skipped | not on the page after reload |
| people | /employees | ​ | admin | skipped | not on the page after reload |
| people | /employees | ​ | admin | skipped | not on the page after reload |
| people | /employees | ​ | admin | skipped | not on the page after reload |
| people | /employees | Views | admin | OK | menu: 0 options |
| people | /employees | Columns | admin | skipped | not on the page after reload |
| people | /employees | Export | admin | skipped | not on the page after reload |
| people | /employees | Refresh | admin | skipped | not on the page after reload |
| people | /employees | Export to Excel | admin | skipped | not on the page after reload |
| people | /employees | Actions for sandbox.admin@example.com | admin | skipped | not on the page after reload |
| people | /employees | Actions for E2E Recruiter | admin | skipped | not on the page after reload |
| people | /employees | Show me how | recruiter | OK | opened dialog: How this page works |
| people | /employees | ​ | recruiter | skipped | not on the page after reload |
| people | /employees | ​ | recruiter | skipped | not on the page after reload |
| people | /employees | ​ | recruiter | skipped | not on the page after reload |
| people | /employees | ​ | recruiter | skipped | not on the page after reload |
| people | /employees | Views | recruiter | OK | menu: 0 options |
| people | /employees | Columns | recruiter | skipped | not on the page after reload |
| people | /employees | Export | recruiter | skipped | not on the page after reload |
| people | /employees | Refresh | recruiter | skipped | not on the page after reload |
| people | /employees | Export to Excel | recruiter | skipped | not on the page after reload |
| people | /employees | Actions for sandbox.admin@example.com | recruiter | skipped | not on the page after reload |
| people | /employees | Actions for E2E Recruiter | recruiter | skipped | not on the page after reload |
| people | /employees | Show me how | employee | OK | opened dialog: How this page works |
| people | /employees | ​ | employee | skipped | not on the page after reload |
| people | /employees | ​ | employee | skipped | not on the page after reload |
| people | /employees | ​ | employee | skipped | not on the page after reload |
| people | /employees | ​ | employee | skipped | not on the page after reload |
| people | /employees | Views | employee | OK | menu: 0 options |
| people | /employees | Columns | employee | skipped | not on the page after reload |
| people | /employees | Export | employee | skipped | not on the page after reload |
| people | /employees | Refresh | employee | skipped | not on the page after reload |
| people | /employees | Export to Excel | employee | skipped | not on the page after reload |
| people | /employees | Actions for sandbox.admin@example.com | employee | skipped | not on the page after reload |
| people | /employees | Actions for E2E Recruiter | employee | skipped | not on the page after reload |
| insights | /autopilot | Ask the agents | admin | OK | opened dialog: HR assistant |
| insights | /autopilot | Run now | admin | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | admin | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | admin | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | admin | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | admin | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | ​ | admin | skipped | not on the page after reload |
| insights | /autopilot | ​ | admin | skipped | not on the page after reload |
| insights | /autopilot | Read | admin | OK | opened dialog: Your HR briefing |
| insights | /autopilot | Journey | admin | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | admin | OK | /jobs |
| insights | /autopilot | Journey | admin | skipped | not on the page after reload |
| insights | /autopilot | Open | admin | OK | /jobs |
| insights | /autopilot | Journey | admin | OK | opened dialog: What the agents did for this candidate |
| insights | /autopilot | Open | admin | OK | /candidates/abf3cb03-cc33-4af8-9ac9-90522ee776ca |
| insights | /autopilot | Journey | admin | OK | opened dialog: What the agents did for this candidate |
| insights | /autopilot | Open | admin | OK | /approvals |
| insights | /autopilot | Journey | admin | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | admin | OK | /jobs |
| insights | /autopilot | Journey | admin | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | admin | OK | /approvals |
| insights | /genai-usage | AI Intelligence settings & limits | admin | OK | /settings/integrations/ai |
| insights | /genai-usage | Export CSV | admin | OK |  |
| insights | /genai-usage | Export cost report (Excel) | admin | OK | opened dialog: Export cost report |
| insights | /genai-usage | Today | admin | OK |  |
| insights | /genai-usage | 7 days | admin | OK |  |
| insights | /genai-usage | 30 days | admin | OK |  |
| insights | /genai-usage | 90 days | admin | OK |  |
| insights | /genai-usage | By module | admin | OK |  |
| insights | /genai-usage | By feature | admin | OK |  |
| insights | /genai-usage | By person | admin | OK |  |
| insights | /genai-usage | By model | admin | OK |  |
| insights | /reports | Show me how | admin | OK | opened dialog: How this page works |
| insights | /reports | Refresh reports | admin | OK |  |
| insights | /reports | Where applications are | admin | OK |  |
| insights | /reports | Job summary | admin | OK |  |
| insights | /reports | Activity log | admin | OK |  |
| insights | /reports | One candidate's history | admin | OK |  |
| insights | /reports | Dropouts & early exits | admin | OK |  |
| insights | /reports | Exit interviews | admin | OK |  |
| insights | /reports | ​ | admin | skipped | not on the page after reload |
| insights | /reports | Download CSV | admin | skipped | not on the page after reload |
| insights | /reports | Save as PDF | admin | skipped | not on the page after reload |
| insights | /autopilot | Ask the agents | recruiter | OK | opened dialog: HR assistant |
| insights | /autopilot | Run now | recruiter | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | recruiter | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | recruiter | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | recruiter | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | recruiter | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | ​ | recruiter | skipped | not on the page after reload |
| insights | /autopilot | ​ | recruiter | skipped | not on the page after reload |
| insights | /autopilot | Read | recruiter | OK | opened dialog: Your HR briefing |
| insights | /autopilot | Journey | recruiter | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | recruiter | OK | /jobs |
| insights | /autopilot | Journey | recruiter | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | recruiter | OK | /jobs |
| insights | /autopilot | Journey | recruiter | OK | opened dialog: What the agents did for this candidate |
| insights | /autopilot | Open | recruiter | OK | /candidates/abf3cb03-cc33-4af8-9ac9-90522ee776ca |
| insights | /autopilot | Journey | recruiter | OK | opened dialog: What the agents did for this candidate |
| insights | /autopilot | Open | recruiter | OK | /approvals |
| insights | /autopilot | Journey | recruiter | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | recruiter | OK | /jobs |
| insights | /autopilot | Journey | recruiter | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | recruiter | OK | /approvals |
| insights | /genai-usage | AI Intelligence settings & limits | recruiter | OK | /settings/integrations/ai |
| insights | /genai-usage | Export CSV | recruiter | OK |  |
| insights | /genai-usage | Export cost report (Excel) | recruiter | OK | opened dialog: Export cost report |
| insights | /genai-usage | Today | recruiter | OK |  |
| insights | /genai-usage | 7 days | recruiter | OK |  |
| insights | /genai-usage | 30 days | recruiter | OK |  |
| insights | /genai-usage | 90 days | recruiter | OK |  |
| insights | /genai-usage | By module | recruiter | OK |  |
| insights | /genai-usage | By feature | recruiter | OK |  |
| insights | /genai-usage | By person | recruiter | OK |  |
| insights | /genai-usage | By model | recruiter | OK |  |
| insights | /reports | Show me how | recruiter | OK | opened dialog: How this page works |
| insights | /reports | Refresh reports | recruiter | OK |  |
| insights | /reports | Where applications are | recruiter | OK |  |
| insights | /reports | Job summary | recruiter | OK |  |
| insights | /reports | Activity log | recruiter | OK |  |
| insights | /reports | One candidate's history | recruiter | OK |  |
| insights | /reports | Dropouts & early exits | recruiter | OK |  |
| insights | /reports | Exit interviews | recruiter | OK |  |
| insights | /reports | ​ | recruiter | skipped | not on the page after reload |
| insights | /reports | Download CSV | recruiter | skipped | not on the page after reload |
| insights | /reports | Save as PDF | recruiter | skipped | not on the page after reload |
| insights | /autopilot | Ask the agents | hiring_manager | OK |  |
| insights | /autopilot | ​ | hiring_manager | skipped | not on the page after reload |
| insights | /autopilot | ​ | hiring_manager | skipped | not on the page after reload |
| insights | /autopilot | Journey | hiring_manager | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | hiring_manager | OK | /jobs |
| insights | /autopilot | Journey | hiring_manager | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | hiring_manager | OK | /jobs |
| insights | /autopilot | Journey | hiring_manager | OK | opened dialog: What the agents did for this candidate |
| insights | /autopilot | Open | hiring_manager | OK | /candidates/abf3cb03-cc33-4af8-9ac9-90522ee776ca |
| insights | /autopilot | Journey | hiring_manager | OK | opened dialog: What the agents did for this candidate |
| insights | /autopilot | Open | hiring_manager | OK | /approvals |
| insights | /autopilot | Journey | hiring_manager | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | hiring_manager | OK | /jobs |
| insights | /autopilot | Journey | hiring_manager | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | hiring_manager | OK | /approvals |
| insights | /reports | Show me how | hiring_manager | OK | opened dialog: How this page works |
| insights | /reports | Refresh reports | hiring_manager | OK |  |
| insights | /reports | Where applications are | hiring_manager | OK |  |
| insights | /reports | Job summary | hiring_manager | OK |  |
| insights | /reports | Activity log | hiring_manager | OK |  |
| insights | /reports | One candidate's history | hiring_manager | OK |  |
| insights | /reports | Dropouts & early exits | hiring_manager | OK |  |
| insights | /reports | ​ | hiring_manager | skipped | not on the page after reload |
| insights | /reports | Download CSV | hiring_manager | skipped | not on the page after reload |
| insights | /reports | Save as PDF | hiring_manager | skipped | not on the page after reload |
| insights | /autopilot | Ask the agents | employee | OK | opened dialog: HR assistant |
| insights | /autopilot | Run now | employee | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | employee | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | employee | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | employee | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | Run now | employee | skipped | changes data - not clicked on the crawl |
| insights | /autopilot | ​ | employee | skipped | not on the page after reload |
| insights | /autopilot | ​ | employee | skipped | not on the page after reload |
| insights | /autopilot | Read | employee | OK | opened dialog: Your HR briefing |
| insights | /autopilot | Journey | employee | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | employee | OK | /jobs |
| insights | /autopilot | Journey | employee | skipped | not on the page after reload |
| insights | /autopilot | Open | employee | OK | /jobs |
| insights | /autopilot | Journey | employee | OK | opened dialog: What the agents did for this candidate |
| insights | /autopilot | Open | employee | OK | /candidates/abf3cb03-cc33-4af8-9ac9-90522ee776ca |
| insights | /autopilot | Journey | employee | OK | opened dialog: What the agents did for this candidate |
| insights | /autopilot | Open | employee | OK | /approvals |
| insights | /autopilot | Journey | employee | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | employee | OK | /jobs |
| insights | /autopilot | Journey | employee | OK | opened dialog: What the agents did for this job |
| insights | /autopilot | Open | employee | OK | /approvals |
| insights | /genai-usage | AI Intelligence settings & limits | employee | OK | /settings/integrations/ai |
| insights | /genai-usage | Export CSV | employee | OK |  |
| insights | /genai-usage | Export cost report (Excel) | employee | OK | opened dialog: Export cost report |
| insights | /genai-usage | Today | employee | OK |  |
| insights | /genai-usage | 7 days | employee | OK |  |
| insights | /genai-usage | 30 days | employee | OK |  |
| insights | /genai-usage | 90 days | employee | OK |  |
| insights | /genai-usage | By module | employee | OK |  |
| insights | /genai-usage | By feature | employee | OK |  |
| insights | /genai-usage | By person | employee | OK |  |
| insights | /genai-usage | By model | employee | OK |  |
| insights | /reports | Show me how | employee | OK | opened dialog: How this page works |
| insights | /reports | Refresh reports | employee | OK |  |
| insights | /reports | Where applications are | employee | OK |  |
| insights | /reports | Job summary | employee | OK |  |
| insights | /reports | Activity log | employee | OK |  |
| insights | /reports | One candidate's history | employee | OK |  |
| insights | /reports | Dropouts & early exits | employee | OK |  |
| insights | /reports | Exit interviews | employee | OK |  |
| insights | /reports | ​ | employee | skipped | not on the page after reload |
| insights | /reports | Download CSV | employee | skipped | not on the page after reload |
| insights | /reports | Save as PDF | employee | skipped | not on the page after reload |
| admin | /setup | Company details | admin | OK | /setup?step=company |
| admin | /setup | 2 Company & offices | admin | skipped | not on the page after reload |
| admin | /setup | Logo & colours | admin | OK | /setup?step=branding |
| admin | /setup | 4 Connect your mailbox | admin | skipped | not on the page after reload |
| admin | /setup | Choose what you use | admin | OK | /setup?step=modules |
| admin | /setup | More options (departments, positions) | admin | OK | /settings/onboarding/org |
| admin | /settings | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings | Company Profile, branding & logo, offices, languages, welcome video | admin | OK | /settings/company/profile |
| admin | /settings | People & access Users, roles & permissions, 2-step verification, sign-in | admin | OK | /settings/people/users |
| admin | /settings | Hiring Hiring stages, screening & AI scoring, interviews, offers, checks, career | admin | skipped | not on the page after reload |
| admin | /settings | Onboarding & employees Onboarding plans, documents & letters, employee fields, o | admin | skipped | not on the page after reload |
| admin | /settings | Communication Mailboxes, email templates, when emails are sent, sent messages | admin | OK | /settings/communication/mailboxes |
| admin | /settings | Integrations AI Intelligence, e-sign, maps, file storage, calendars & meetings | admin | OK | /settings/integrations/connections |
| admin | /settings | Automation Who approves what, and in which order | admin | OK | /settings/automation/approvals |
| admin | /settings | Data & privacy Custom fields, imports & exports, sample files, retention, consen | admin | skipped | not on the page after reload |
| admin | /settings | Billing & licence Your plan, employees counted, usage | admin | OK | /settings/billing/usage |
| admin | /settings | Advanced Every setting in one long list - for experts | admin | OK | /settings/advanced/all |
| admin | /developers | API reference | admin | OK | new tab: http://sandbox.localhost:8010/api/public/v1/docs |
| admin | /developers | Revoke | admin | skipped | changes data - not clicked on the crawl |
| admin | /developers | Show as table | admin | OK |  |
| admin | /developers | Send test ping | admin | skipped | changes data - not clicked on the crawl |
| admin | /developers | Delivery log | admin | OK | opened dialog: Delivery log |
| admin | /settings/company/profile | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/company/profile | All settings | admin | OK | /settings |
| admin | /settings/company/profile | Company profile | admin | OK |  |
| admin | /settings/company/profile | Branding & logo | admin | OK | /settings/company/branding |
| admin | /settings/company/profile | Offices & locations | admin | OK | /settings/company/offices |
| admin | /settings/company/profile | Languages & wording | admin | OK | /settings/company/languages |
| admin | /settings/company/profile | Welcome video & tours | admin | OK | /settings/company/media |
| admin | /settings/company/profile | Policies & handbook | admin | OK | /settings/company/policies |
| admin | /settings/company/profile | Modules | admin | OK | /settings/company/modules |
| admin | /settings/company/profile | Edit | admin | OK |  |
| admin | /settings/company/profile | History | admin | OK | opened dialog: The public address of the web app (welcome portal, candidate |
| admin | /settings/company/profile | Edit | admin | OK |  |
| admin | /settings/company/profile | History | admin | OK | opened dialog: Registered office address, printed in the footer of every le |
| admin | /settings/company/profile | Edit | admin | OK |  |
| admin | /settings/company/profile | History | admin | OK | opened dialog: Default currency for salaries, offers and budgets. - history |
| admin | /settings/company/profile | Edit | admin | OK |  |
| admin | /settings/company/profile | History | admin | OK | opened dialog: The name people see in the app, emails and the career site.  |
| admin | /settings/company/profile | Edit | admin | OK |  |
| admin | /settings/company/profile | History | admin | OK | opened dialog: Links to your privacy policy, terms and similar pages. - his |
| admin | /settings/company/profile | Edit | admin | OK |  |
| admin | /settings/company/profile | History | admin | OK | opened dialog: Default language and number/date formatting. - history |
| admin | /settings/company/profile | Edit | admin | OK |  |
| admin | /settings/company/profile | History | admin | OK | opened dialog: Where people are told to write for help. - history |
| admin | /settings/company/profile | Edit | admin | OK |  |
| admin | /settings/company/profile | History | admin | OK | opened dialog: First day of the week in calendars. - history |
| admin | /settings/company/profile | Edit | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | History | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | Edit | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | History | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | Edit | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | History | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | Edit | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | History | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | Edit | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | History | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | Edit | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | History | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | Edit | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | History | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | Edit | admin | skipped | not on the page after reload |
| admin | /settings/company/profile | History | admin | skipped | not on the page after reload |
| admin | /settings/company/branding | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/company/branding | All settings | admin | OK | /settings |
| admin | /settings/company/branding | Company profile | admin | OK | /settings/company/profile |
| admin | /settings/company/branding | Branding & logo | admin | OK | already on this page |
| admin | /settings/company/branding | Offices & locations | admin | OK | /settings/company/offices |
| admin | /settings/company/branding | Languages & wording | admin | OK | /settings/company/languages |
| admin | /settings/company/branding | Welcome video & tours | admin | OK | /settings/company/media |
| admin | /settings/company/branding | Policies & handbook | admin | OK | /settings/company/policies |
| admin | /settings/company/branding | Modules | admin | OK | /settings/company/modules |
| admin | /settings/company/branding | Open | admin | OK | /settings/company/profile |
| admin | /settings/company/branding | Open | admin | OK |  |
| admin | /settings/company/branding | Open | admin | OK | /settings/company/media |
| admin | /settings/company/branding | Upload logo | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/branding | Save | admin | OK |  |
| admin | /settings/company/offices | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/company/offices | All settings | admin | OK | /settings |
| admin | /settings/company/offices | Company profile | admin | OK | /settings/company/profile |
| admin | /settings/company/offices | Branding & logo | admin | OK | /settings/company/branding |
| admin | /settings/company/offices | Offices & locations | admin | OK | already on this page |
| admin | /settings/company/offices | Languages & wording | admin | OK | /settings/company/languages |
| admin | /settings/company/offices | Welcome video & tours | admin | OK | /settings/company/media |
| admin | /settings/company/offices | Policies & handbook | admin | OK | /settings/company/policies |
| admin | /settings/company/offices | Modules | admin | OK | /settings/company/modules |
| admin | /settings/company/languages | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/company/languages | All settings | admin | OK | /settings |
| admin | /settings/company/languages | Company profile | admin | OK | /settings/company/profile |
| admin | /settings/company/languages | Branding & logo | admin | OK | /settings/company/branding |
| admin | /settings/company/languages | Offices & locations | admin | OK | /settings/company/offices |
| admin | /settings/company/languages | Languages & wording | admin | OK | already on this page |
| admin | /settings/company/languages | Welcome video & tours | admin | OK | /settings/company/media |
| admin | /settings/company/languages | Policies & handbook | admin | OK | /settings/company/policies |
| admin | /settings/company/languages | Modules | admin | OK | /settings/company/modules |
| admin | /settings/company/languages | English | admin | skipped | not on the page after reload |
| admin | /settings/company/media | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/company/media | All settings | admin | OK | /settings |
| admin | /settings/company/media | Company profile | admin | OK | /settings/company/profile |
| admin | /settings/company/media | Branding & logo | admin | OK | /settings/company/branding |
| admin | /settings/company/media | Offices & locations | admin | OK | /settings/company/offices |
| admin | /settings/company/media | Languages & wording | admin | OK | /settings/company/languages |
| admin | /settings/company/media | Welcome video & tours | admin | OK | already on this page |
| admin | /settings/company/media | Policies & handbook | admin | OK | /settings/company/policies |
| admin | /settings/company/media | Modules | admin | OK | /settings/company/modules |
| admin | /settings/company/media | What does this mean? Short clips people can watch instead of reading. MP4 or Web | admin | skipped | not on the page after reload |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/media | Upload | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/company/policies | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/company/policies | All settings | admin | OK | /settings |
| admin | /settings/company/policies | Company profile | admin | OK | /settings/company/profile |
| admin | /settings/company/policies | Branding & logo | admin | OK | /settings/company/branding |
| admin | /settings/company/policies | Offices & locations | admin | OK | /settings/company/offices |
| admin | /settings/company/policies | Languages & wording | admin | OK | /settings/company/languages |
| admin | /settings/company/policies | Welcome video & tours | admin | OK | /settings/company/media |
| admin | /settings/company/policies | Policies & handbook | admin | OK | already on this page |
| admin | /settings/company/policies | Modules | admin | OK | /settings/company/modules |
| admin | /settings/company/policies | choose files | admin | OK |  |
| admin | /settings/company/policies | Download a sample handbook | admin | OK |  |
| admin | /settings/company/modules | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/company/modules | All settings | admin | OK | /settings |
| admin | /settings/company/modules | Company profile | admin | OK | /settings/company/profile |
| admin | /settings/company/modules | Branding & logo | admin | OK | /settings/company/branding |
| admin | /settings/company/modules | Offices & locations | admin | OK | /settings/company/offices |
| admin | /settings/company/modules | Languages & wording | admin | OK | /settings/company/languages |
| admin | /settings/company/modules | Welcome video & tours | admin | OK | /settings/company/media |
| admin | /settings/company/modules | Policies & handbook | admin | OK | /settings/company/policies |
| admin | /settings/company/modules | Modules | admin | OK | already on this page |
| admin | /settings/people/users | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/people/users | All settings | admin | OK | /settings |
| admin | /settings/people/users | Users & their roles | admin | OK |  |
| admin | /settings/people/users | Roles & permissions | admin | OK | /settings/people/roles |
| admin | /settings/people/users | Sign-in & passwords | admin | OK | /settings/people/signin |
| admin | /settings/people/users | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/people/users | Recruiter | admin | skipped | not on the page after reload |
| admin | /settings/people/users | Send password reset | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/people/users | HR Admin | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/people/users | Send password reset | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/people/users | Switch off | admin | OK | opened dialog: Switch off E2E Recruiter's account? |
| admin | /settings/people/users | Hiring manager | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/people/users | Send password reset | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/people/users | Switch off | admin | OK | opened dialog: Switch off E2E Hiring Manager's account? |
| admin | /settings/people/users | Interviewer | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/people/users | Send password reset | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/people/users | Switch off | admin | OK | opened dialog: Switch off E2E Interviewer's account? |
| admin | /settings/people/two-step | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/people/two-step | All settings | admin | OK | /settings |
| admin | /settings/people/two-step | Users & their roles | admin | OK | /settings/people/users |
| admin | /settings/people/two-step | Roles & permissions | admin | OK | /settings/people/roles |
| admin | /settings/people/two-step | Sign-in & passwords | admin | OK | /settings/people/signin |
| admin | /settings/people/two-step | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/people/two-step | Recruiter | admin | skipped | not on the page after reload |
| admin | /settings/people/two-step | Send password reset | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/people/two-step | HR Admin | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/people/two-step | Send password reset | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/people/two-step | Switch off | admin | OK | opened dialog: Switch off E2E Recruiter's account? |
| admin | /settings/people/two-step | Hiring manager | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/people/two-step | Send password reset | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/people/two-step | Switch off | admin | OK | opened dialog: Switch off E2E Hiring Manager's account? |
| admin | /settings/people/two-step | Interviewer | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/people/two-step | Send password reset | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/people/two-step | Switch off | admin | OK | opened dialog: Switch off E2E Interviewer's account? |
| admin | /settings/people/signin | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/people/signin | All settings | admin | OK | /settings |
| admin | /settings/people/signin | Users & their roles | admin | OK | /settings/people/users |
| admin | /settings/people/signin | Roles & permissions | admin | OK | /settings/people/roles |
| admin | /settings/people/signin | Sign-in & passwords | admin | OK | already on this page |
| admin | /settings/people/signin | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | Edit | admin | OK |  |
| admin | /settings/people/signin | History | admin | OK | opened dialog: How long a sign-in lasts before it must be refreshed. - hist |
| admin | /settings/people/signin | Edit | admin | OK |  |
| admin | /settings/people/signin | History | admin | OK | opened dialog: How long an account stays locked after too many failed sign- |
| admin | /settings/people/signin | Edit | admin | OK |  |
| admin | /settings/people/signin | History | admin | OK | opened dialog: Require 2-step verification for every user. - history |
| admin | /settings/people/signin | Edit | admin | OK |  |
| admin | /settings/people/signin | History | admin | OK | opened dialog: How many previous passwords cannot be reused. - history |
| admin | /settings/people/signin | Edit | admin | OK |  |
| admin | /settings/people/signin | History | admin | OK | opened dialog: Require letters, numbers and symbols in passwords. - history |
| admin | /settings/people/signin | Edit | admin | OK |  |
| admin | /settings/people/signin | History | admin | OK | opened dialog: How long a trusted device skips the 2-step code. - history |
| admin | /settings/people/signin | Edit | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | History | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | Edit | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | History | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | Edit | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | History | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | Edit | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | History | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | Edit | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | History | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | Edit | admin | skipped | not on the page after reload |
| admin | /settings/people/signin | History | admin | skipped | not on the page after reload |
| admin | /settings/people/review | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/people/review | All settings | admin | OK | /settings |
| admin | /settings/people/review | Users & their roles | admin | OK | /settings/people/users |
| admin | /settings/people/review | Roles & permissions | admin | OK | /settings/people/roles |
| admin | /settings/people/review | Sign-in & passwords | admin | OK | /settings/people/signin |
| admin | /settings/people/review | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/people/review | Access review | admin | OK | already on this page |
| admin | /settings/people/review | Choose a permission | admin | skipped | not on the page after reload |
| admin | /settings/hiring/stages | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/stages | All settings | admin | OK | /settings |
| admin | /settings/hiring/stages | Hiring stages & job requests | admin | OK |  |
| admin | /settings/hiring/stages | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/stages | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/stages | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/stages | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/stages | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/stages | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/stages | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/stages | Hiring stages | admin | OK |  |
| admin | /settings/hiring/stages | Job requests | admin | OK |  |
| admin | /settings/hiring/stages | Default Hiring Pipeline (default) | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/screening | All settings | admin | OK | /settings |
| admin | /settings/hiring/screening | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/screening | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/screening | Other hiring settings | admin | OK | already on this page |
| admin | /settings/hiring/screening | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/screening | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/screening | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/screening | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/screening | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: pro_rata = only the months of the budget year after their la |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Removed candidates stay in the Recycle bin this many days, t |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Send the documents form automatically once the salary is app |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: The joining documents asked for after the salary is approved |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: How many extra days to try when no slot works. - history |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: How many slots a candidate is offered. - history |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Location of the interview tracker workbook (if you use one). |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Retries when the tracker is open in Excel. - history |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Your company's own meeting room link, used when the meeting  |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: After a shortlist, arrange the interview automatically, or l |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: When a closed job goes to the bin, keep its candidates' prof |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Move closed jobs to the Recycle bin automatically (job + its |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Remind the candidate to choose a joining date after these ho |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Remind admins when a joiner starting within this many days s |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Remind the job's owner this many days before an unsigned off |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: An expected salary up to this % above the job's band goes fo |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Ask a shortlisted candidate for missing salary details autom |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Ask candidates to upload a payslip on the salary form. - his |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Send the salary form only after this interview round is clea |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Remind the candidate to fill the salary form after these hou |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: Match score (0-100) at or above which a candidate is suggest |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: The most candidates a job's shortlist may hold before automa |
| admin | /settings/hiring/screening | Edit | admin | OK |  |
| admin | /settings/hiring/screening | History | admin | OK | opened dialog: How many working hours an automatic shortlist can be undone. |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/screening | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/interviews | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/interviews | All settings | admin | OK | /settings |
| admin | /settings/hiring/interviews | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/interviews | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/interviews | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/interviews | Interview scheduling | admin | OK | already on this page |
| admin | /settings/hiring/interviews | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/interviews | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/interviews | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/interviews | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/interviews | Open | admin | OK | /interviews/availability |
| admin | /settings/hiring/interviews | Open | admin | OK | /interviews/interviewers |
| admin | /settings/hiring/interviews | Open | admin | OK | /interviews/interviewers?tab=pools |
| admin | /settings/hiring/interviews | Edit | admin | OK |  |
| admin | /settings/hiring/interviews | History | admin | OK | opened dialog: How many extra days to try when no slot works. - history |
| admin | /settings/hiring/interviews | Edit | admin | OK |  |
| admin | /settings/hiring/interviews | History | admin | OK | opened dialog: How many slots a candidate is offered. - history |
| admin | /settings/hiring/interviews | Edit | admin | OK |  |
| admin | /settings/hiring/interviews | History | admin | OK | opened dialog: Your company's own meeting room link, used when the meeting  |
| admin | /settings/hiring/interviews | Edit | admin | OK |  |
| admin | /settings/hiring/interviews | History | admin | OK | opened dialog: After a shortlist, arrange the interview automatically, or l |
| admin | /settings/hiring/interviews | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/interviews | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/interviews | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/interviews | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/interviews | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/interviews | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/interviews | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/interviews | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/availability | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/availability | All settings | admin | OK | /settings |
| admin | /settings/hiring/availability | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/availability | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/availability | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/availability | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/availability | Interviewer availability & salary parts | admin | OK | already on this page |
| admin | /settings/hiring/availability | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/availability | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/availability | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/offers | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/offers | All settings | admin | OK | /settings |
| admin | /settings/hiring/offers | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/offers | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/offers | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/offers | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/offers | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/offers | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/offers | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/offers | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/offers | Hiring stages | admin | OK |  |
| admin | /settings/hiring/offers | Job requests | admin | OK |  |
| admin | /settings/hiring/offers | Default Hiring Pipeline (default) | admin | skipped | not on the page after reload |
| admin | /settings/hiring/bgv | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/bgv | All settings | admin | OK | /settings |
| admin | /settings/hiring/bgv | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/bgv | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/bgv | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/bgv | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/bgv | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/bgv | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/bgv | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/bgv | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/bgv | Hiring stages | admin | OK |  |
| admin | /settings/hiring/bgv | Job requests | admin | OK |  |
| admin | /settings/hiring/bgv | Default Hiring Pipeline (default) | admin | skipped | not on the page after reload |
| admin | /settings/hiring/documents | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/documents | All settings | admin | OK | /settings |
| admin | /settings/hiring/documents | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/documents | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/documents | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/documents | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/documents | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/documents | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/documents | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/documents | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/documents | Hiring stages | admin | OK |  |
| admin | /settings/hiring/documents | Job requests | admin | OK |  |
| admin | /settings/hiring/documents | Default Hiring Pipeline (default) | admin | skipped | not on the page after reload |
| admin | /settings/hiring/contacts | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/contacts | All settings | admin | OK | /settings |
| admin | /settings/hiring/contacts | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/contacts | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/contacts | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/contacts | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/contacts | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/contacts | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/contacts | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/contacts | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/contacts | Hiring stages | admin | OK |  |
| admin | /settings/hiring/contacts | Job requests | admin | OK |  |
| admin | /settings/hiring/contacts | Default Hiring Pipeline (default) | admin | skipped | not on the page after reload |
| admin | /settings/hiring/budgets | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/budgets | All settings | admin | OK | /settings |
| admin | /settings/hiring/budgets | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/budgets | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/budgets | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/budgets | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/budgets | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/budgets | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/budgets | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/budgets | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/budgets | Hiring stages | admin | OK |  |
| admin | /settings/hiring/budgets | Job requests | admin | OK |  |
| admin | /settings/hiring/budgets | Default Hiring Pipeline (default) | admin | skipped | not on the page after reload |
| admin | /settings/hiring/closed-jobs | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/closed-jobs | All settings | admin | OK | /settings |
| admin | /settings/hiring/closed-jobs | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/closed-jobs | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/closed-jobs | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/closed-jobs | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/closed-jobs | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/closed-jobs | Closed jobs | admin | OK | already on this page |
| admin | /settings/hiring/closed-jobs | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/closed-jobs | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/closed-jobs | Edit | admin | OK |  |
| admin | /settings/hiring/closed-jobs | History | admin | OK | opened dialog: When a closed job goes to the bin, keep its candidates' prof |
| admin | /settings/hiring/closed-jobs | Edit | admin | OK |  |
| admin | /settings/hiring/closed-jobs | History | admin | OK | opened dialog: Move closed jobs to the Recycle bin automatically (job + its |
| admin | /settings/hiring/closed-jobs | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/closed-jobs | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/closed-jobs | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/closed-jobs | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/careers | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/careers | All settings | admin | OK | /settings |
| admin | /settings/hiring/careers | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/careers | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/careers | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/careers | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/careers | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/careers | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/careers | Careers site | admin | OK | already on this page |
| admin | /settings/hiring/careers | Job boards | admin | OK | /settings/hiring/boards |
| admin | /settings/hiring/careers | Edit | admin | OK |  |
| admin | /settings/hiring/careers | History | admin | OK | opened dialog: Questions and answers for applicants: a list of {question, a |
| admin | /settings/hiring/careers | Edit | admin | OK |  |
| admin | /settings/hiring/careers | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/careers | Edit | admin | skipped | not on the page after reload |
| admin | /settings/hiring/careers | History | admin | skipped | not on the page after reload |
| admin | /settings/hiring/boards | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/hiring/boards | All settings | admin | OK | /settings |
| admin | /settings/hiring/boards | Hiring stages & job requests | admin | OK | /settings/hiring/stages |
| admin | /settings/hiring/boards | Scoring rules | admin | OK | /settings/hiring/scoring |
| admin | /settings/hiring/boards | Other hiring settings | admin | OK | /settings/hiring/screening |
| admin | /settings/hiring/boards | Interview scheduling | admin | OK | /settings/hiring/interviews |
| admin | /settings/hiring/boards | Interviewer availability & salary parts | admin | OK | /settings/hiring/availability |
| admin | /settings/hiring/boards | Closed jobs | admin | OK | /settings/hiring/closed-jobs |
| admin | /settings/hiring/boards | Careers site | admin | OK | /settings/hiring/careers |
| admin | /settings/hiring/boards | Job boards | admin | OK | already on this page |
| admin | /settings/hiring/boards | Connect LinkedIn | admin | OK |  |
| admin | /settings/onboarding/plans | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/plans | All settings | admin | OK | /settings |
| admin | /settings/onboarding/plans | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/plans | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/plans | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/plans | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/plans | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/plans | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/plans | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/plans | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/plans | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/plans | Save | admin | OK |  |
| admin | /settings/onboarding/employee-id | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/employee-id | All settings | admin | OK | /settings |
| admin | /settings/onboarding/employee-id | Employee ID | admin | OK |  |
| admin | /settings/onboarding/employee-id | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/employee-id | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/employee-id | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/employee-id | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/employee-id | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/employee-id | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/employee-id | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/employee-id | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/employee-id | Save | admin | OK |  |
| admin | /settings/onboarding/employee-rules | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/employee-rules | All settings | admin | OK | /settings |
| admin | /settings/onboarding/employee-rules | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/employee-rules | Employee rules | admin | OK | already on this page |
| admin | /settings/onboarding/employee-rules | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/employee-rules | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/employee-rules | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/employee-rules | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/employee-rules | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/employee-rules | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/employee-rules | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/employee-rules | {first}.{last} | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/employee-rules | + Add rule | admin | OK |  |
| admin | /settings/onboarding/employee-rules | + Add rule | admin | OK |  |
| admin | /settings/onboarding/employee-rules | Save | admin | OK |  |
| admin | /settings/onboarding/joining-form | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/joining-form | All settings | admin | OK | /settings |
| admin | /settings/onboarding/joining-form | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/joining-form | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/joining-form | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/joining-form | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/joining-form | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/joining-form | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/joining-form | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/joining-form | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/joining-form | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/joining-form | Save | admin | OK |  |
| admin | /settings/onboarding/documents | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/documents | All settings | admin | OK | /settings |
| admin | /settings/onboarding/documents | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/documents | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/documents | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/documents | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/documents | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/documents | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/documents | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/documents | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/documents | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/documents | Save | admin | OK |  |
| admin | /settings/onboarding/exit-checklist | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/exit-checklist | All settings | admin | OK | /settings |
| admin | /settings/onboarding/exit-checklist | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/exit-checklist | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/exit-checklist | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/exit-checklist | Exit checklist | admin | OK | already on this page |
| admin | /settings/onboarding/exit-checklist | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/exit-checklist | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/exit-checklist | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/exit-checklist | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/exit-checklist | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-checklist | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-checklist | IT | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-checklist | Revoke app login + mailbox | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-checklist | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-checklist | Admin | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-checklist | Return of cards (one line each) | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-checklist | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-checklist | Finance | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-checklist | By hand (Mark done) | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-checklist | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-checklist | Manager | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-checklist | By hand (Mark done) | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-checklist | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-checklist | HR | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-checklist | Exit interview + letters | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-checklist | + Add item | admin | OK |  |
| admin | /settings/onboarding/exit-checklist | Save | admin | OK |  |
| admin | /settings/onboarding/after-exit | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/after-exit | All settings | admin | OK | /settings |
| admin | /settings/onboarding/after-exit | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/after-exit | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/after-exit | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/after-exit | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/after-exit | After exit | admin | OK | already on this page |
| admin | /settings/onboarding/after-exit | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/after-exit | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/after-exit | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/after-exit | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/after-exit | Save | admin | OK |  |
| admin | /settings/onboarding/letters | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/letters | All settings | admin | OK | /settings |
| admin | /settings/onboarding/letters | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/letters | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/letters | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/letters | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/letters | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/letters | Letters | admin | OK | already on this page |
| admin | /settings/onboarding/letters | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/letters | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/letters | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/letters | Upload signature image | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/letters | Use brand colour | admin | OK |  |
| admin | /settings/onboarding/letters | Send test to me | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/letters | Offer | admin | OK |  |
| admin | /settings/onboarding/letters | Joining | admin | OK |  |
| admin | /settings/onboarding/letters | Appointment | admin | OK |  |
| admin | /settings/onboarding/letters | Confirmation | admin | OK |  |
| admin | /settings/onboarding/letters | Relieving | admin | OK |  |
| admin | /settings/onboarding/letters | Experience | admin | OK |  |
| admin | /settings/onboarding/leavers | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/leavers | All settings | admin | OK | /settings |
| admin | /settings/onboarding/leavers | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/leavers | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/leavers | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/leavers | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/leavers | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/leavers | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/leavers | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/leavers | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/leavers | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/leavers | Save | admin | OK |  |
| admin | /settings/onboarding/fields | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/fields | All settings | admin | OK | /settings |
| admin | /settings/onboarding/fields | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/fields | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/fields | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/fields | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/fields | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/fields | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/fields | Employee fields | admin | OK | already on this page |
| admin | /settings/onboarding/fields | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/fields | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/fields | candidate | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/fields | text | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/org | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/org | All settings | admin | OK | /settings |
| admin | /settings/onboarding/org | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/org | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/org | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/org | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/org | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/org | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/org | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/org | Org structure | admin | OK | already on this page |
| admin | /settings/onboarding/org | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/employees | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/employees | All settings | admin | OK | /settings |
| admin | /settings/onboarding/employees | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/employees | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/employees | Exit interview | admin | OK | /settings/onboarding/exit-interview |
| admin | /settings/onboarding/employees | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/employees | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/employees | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/employees | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/employees | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/employees | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/employees | Employee records | admin | OK | already on this page |
| admin | /settings/onboarding/employees | pan | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/employees | Reveal (audited) | admin | OK |  |
| admin | /settings/onboarding/employees | pan | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/employees | Reveal (audited) | admin | OK |  |
| admin | /settings/performance/cycles | Back to Settings | admin | OK | /settings |
| admin | /settings/performance/rules | Back to Settings | admin | OK | /settings |
| admin | /settings/helpdesk/main | Back to Settings | admin | OK | /settings |
| admin | /settings/helpdesk/asset-types | Back to Settings | admin | OK | /settings |
| admin | /settings/helpdesk/exit-reasons | Back to Settings | admin | OK | /settings |
| admin | /settings/helpdesk/rules | Back to Settings | admin | OK | /settings |
| admin | /settings/communication/mailboxes | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/communication/mailboxes | All settings | admin | OK | /settings |
| admin | /settings/communication/mailboxes | Mailboxes | admin | OK |  |
| admin | /settings/communication/mailboxes | Email templates | admin | OK | /settings/communication/templates |
| admin | /settings/communication/mailboxes | Email design | admin | OK | /settings/communication/email-design |
| admin | /settings/communication/mailboxes | When emails are sent | admin | OK | /settings/communication/rules |
| admin | /settings/communication/mailboxes | Sent messages | admin | OK | /settings/communication/log |
| admin | /settings/communication/mailboxes | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/communication/mailboxes | Connect | admin | OK | opened dialog: Connect HR Mailbox |
| admin | /settings/communication/templates | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/communication/templates | All settings | admin | OK | /settings |
| admin | /settings/communication/templates | Mailboxes | admin | OK | /settings/communication/mailboxes |
| admin | /settings/communication/templates | Email templates | admin | OK | already on this page |
| admin | /settings/communication/templates | Email design | admin | OK | /settings/communication/email-design |
| admin | /settings/communication/templates | When emails are sent | admin | OK | /settings/communication/rules |
| admin | /settings/communication/templates | Sent messages | admin | OK | /settings/communication/log |
| admin | /settings/communication/templates | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/communication/templates | Edit | admin | OK | opened dialog: Offer letter (email)  The offer letter by email when DocuSig |
| admin | /settings/communication/templates | Edit | admin | OK | opened dialog: User invite |
| admin | /settings/communication/email-design | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/communication/email-design | All settings | admin | OK | /settings |
| admin | /settings/communication/email-design | Mailboxes | admin | OK | /settings/communication/mailboxes |
| admin | /settings/communication/email-design | Email templates | admin | OK | /settings/communication/templates |
| admin | /settings/communication/email-design | Email design | admin | OK | already on this page |
| admin | /settings/communication/email-design | When emails are sent | admin | OK | /settings/communication/rules |
| admin | /settings/communication/email-design | Sent messages | admin | OK | /settings/communication/log |
| admin | /settings/communication/email-design | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/communication/email-design | Confetti | admin | skipped | not on the page after reload |
| admin | /settings/communication/email-design | Fireworks | admin | skipped | not on the page after reload |
| admin | /settings/communication/email-design | Balloons | admin | skipped | not on the page after reload |
| admin | /settings/communication/email-design | Welcome wave | admin | skipped | not on the page after reload |
| admin | /settings/communication/email-design | Welcome sparkle | admin | skipped | not on the page after reload |
| admin | /settings/communication/email-design | Welcome confetti | admin | skipped | not on the page after reload |
| admin | /settings/communication/email-design | No banner No banner | admin | OK |  |
| admin | /settings/communication/email-design | Upload your own banner | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/communication/email-design | Send test to me | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/communication/email-design | Selection / offer | admin | OK |  |
| admin | /settings/communication/email-design | Welcome / joining | admin | OK |  |
| admin | /settings/communication/email-design | Relieving / experience | admin | OK |  |
| admin | /settings/communication/email-design | Plain-text version | admin | OK |  |
| admin | /settings/communication/rules | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/communication/rules | All settings | admin | OK | /settings |
| admin | /settings/communication/rules | Mailboxes | admin | OK | /settings/communication/mailboxes |
| admin | /settings/communication/rules | Email templates | admin | OK | /settings/communication/templates |
| admin | /settings/communication/rules | Email design | admin | OK | /settings/communication/email-design |
| admin | /settings/communication/rules | When emails are sent | admin | OK | already on this page |
| admin | /settings/communication/rules | Sent messages | admin | OK | /settings/communication/log |
| admin | /settings/communication/rules | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/communication/log | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/communication/log | All settings | admin | OK | /settings |
| admin | /settings/communication/log | Mailboxes | admin | OK | /settings/communication/mailboxes |
| admin | /settings/communication/log | Email templates | admin | OK | /settings/communication/templates |
| admin | /settings/communication/log | Email design | admin | OK | /settings/communication/email-design |
| admin | /settings/communication/log | When emails are sent | admin | OK | /settings/communication/rules |
| admin | /settings/communication/log | Sent messages | admin | OK | already on this page |
| admin | /settings/communication/log | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/communication/log | Resend | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/communication/log | Resend | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/communication/log | Resend | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/communication/log | Resend | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/communication/unsubscribed | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/communication/unsubscribed | All settings | admin | OK | /settings |
| admin | /settings/communication/unsubscribed | Mailboxes | admin | OK | /settings/communication/mailboxes |
| admin | /settings/communication/unsubscribed | Email templates | admin | OK | /settings/communication/templates |
| admin | /settings/communication/unsubscribed | Email design | admin | OK | /settings/communication/email-design |
| admin | /settings/communication/unsubscribed | When emails are sent | admin | OK | /settings/communication/rules |
| admin | /settings/communication/unsubscribed | Sent messages | admin | OK | /settings/communication/log |
| admin | /settings/communication/unsubscribed | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/communication/unsubscribed | Unsubscribed people | admin | OK | already on this page |
| admin | /settings/integrations/connections | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/integrations/connections | All settings | admin | OK | /settings |
| admin | /settings/integrations/connections | All connected services | admin | OK |  |
| admin | /settings/integrations/connections | Test email provider | admin | OK | /settings/integrations/test-email |
| admin | /settings/integrations/connections | AI Intelligence & HR assistant | admin | OK | /settings/integrations/ai |
| admin | /settings/integrations/connections | E-sign | admin | OK | /settings/integrations/esign |
| admin | /settings/integrations/connections | Calendars & meetings | admin | OK | /settings/integrations/calendars |
| admin | /settings/integrations/connections | Maps | admin | OK | /settings/integrations/maps |
| admin | /settings/integrations/connections | File storage | admin | OK | /settings/integrations/storage |
| admin | /settings/integrations/connections | Job boards | admin | OK | /settings/integrations/job-boards |
| admin | /settings/integrations/connections | Connect a service | admin | OK | opened dialog: New connection |
| admin | /settings/integrations/connections | Test | admin | OK |  |
| admin | /settings/integrations/connections | Edit | admin | OK | opened dialog: Edit Anthropic (platform key) |
| admin | /settings/integrations/connections | Disconnect | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/integrations/test-email | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/integrations/test-email | All settings | admin | OK | /settings |
| admin | /settings/integrations/test-email | All connected services | admin | OK | /settings/integrations/connections |
| admin | /settings/integrations/test-email | Test email provider | admin | OK | already on this page |
| admin | /settings/integrations/test-email | AI Intelligence & HR assistant | admin | OK | /settings/integrations/ai |
| admin | /settings/integrations/test-email | E-sign | admin | OK | /settings/integrations/esign |
| admin | /settings/integrations/test-email | Calendars & meetings | admin | OK | /settings/integrations/calendars |
| admin | /settings/integrations/test-email | Maps | admin | OK | /settings/integrations/maps |
| admin | /settings/integrations/test-email | File storage | admin | OK | /settings/integrations/storage |
| admin | /settings/integrations/test-email | Job boards | admin | OK | /settings/integrations/job-boards |
| admin | /settings/integrations/test-email | Show who would move | admin | OK |  |
| admin | /settings/integrations/esign | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/integrations/esign | All settings | admin | OK | /settings |
| admin | /settings/integrations/esign | All connected services | admin | OK | /settings/integrations/connections |
| admin | /settings/integrations/esign | Test email provider | admin | OK | /settings/integrations/test-email |
| admin | /settings/integrations/esign | AI Intelligence & HR assistant | admin | OK | /settings/integrations/ai |
| admin | /settings/integrations/esign | E-sign | admin | OK | already on this page |
| admin | /settings/integrations/esign | Calendars & meetings | admin | OK | /settings/integrations/calendars |
| admin | /settings/integrations/esign | Maps | admin | OK | /settings/integrations/maps |
| admin | /settings/integrations/esign | File storage | admin | OK | /settings/integrations/storage |
| admin | /settings/integrations/esign | Job boards | admin | OK | /settings/integrations/job-boards |
| admin | /settings/integrations/esign | Connect DocuSign | admin | OK | /oauth/auth?(sign-in details removed) |
| admin | /settings/integrations/calendars | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/integrations/calendars | All settings | admin | OK | /settings |
| admin | /settings/integrations/calendars | All connected services | admin | OK | /settings/integrations/connections |
| admin | /settings/integrations/calendars | Test email provider | admin | OK | /settings/integrations/test-email |
| admin | /settings/integrations/calendars | AI Intelligence & HR assistant | admin | OK | /settings/integrations/ai |
| admin | /settings/integrations/calendars | E-sign | admin | OK | /settings/integrations/esign |
| admin | /settings/integrations/calendars | Calendars & meetings | admin | OK | already on this page |
| admin | /settings/integrations/calendars | Maps | admin | OK | /settings/integrations/maps |
| admin | /settings/integrations/calendars | File storage | admin | OK | /settings/integrations/storage |
| admin | /settings/integrations/calendars | Job boards | admin | OK | /settings/integrations/job-boards |
| admin | /settings/integrations/calendars | Connect Google Calendar | admin | OK | /v3/signin/identifier?(sign-in details removed) |
| admin | /settings/integrations/maps | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/integrations/maps | All settings | admin | OK | /settings |
| admin | /settings/integrations/maps | All connected services | admin | OK | /settings/integrations/connections |
| admin | /settings/integrations/maps | Test email provider | admin | OK | /settings/integrations/test-email |
| admin | /settings/integrations/maps | AI Intelligence & HR assistant | admin | OK | /settings/integrations/ai |
| admin | /settings/integrations/maps | E-sign | admin | OK | /settings/integrations/esign |
| admin | /settings/integrations/maps | Calendars & meetings | admin | OK | /settings/integrations/calendars |
| admin | /settings/integrations/maps | Maps | admin | OK | already on this page |
| admin | /settings/integrations/maps | File storage | admin | OK | /settings/integrations/storage |
| admin | /settings/integrations/maps | Job boards | admin | OK | /settings/integrations/job-boards |
| admin | /settings/integrations/maps | Edit | admin | OK |  |
| admin | /settings/integrations/maps | History | admin | OK | opened dialog: Look addresses up online (OpenStreetMap) when they are typed |
| admin | /settings/integrations/maps | Edit | admin | OK |  |
| admin | /settings/integrations/maps | History | admin | OK | opened dialog: The map picture service. Change it only if you use your own  |
| admin | /settings/integrations/maps | Edit | admin | skipped | not on the page after reload |
| admin | /settings/integrations/maps | History | admin | skipped | not on the page after reload |
| admin | /settings/integrations/maps | Edit | admin | skipped | not on the page after reload |
| admin | /settings/integrations/maps | History | admin | skipped | not on the page after reload |
| admin | /settings/integrations/storage | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/integrations/storage | All settings | admin | OK | /settings |
| admin | /settings/integrations/storage | All connected services | admin | OK | /settings/integrations/connections |
| admin | /settings/integrations/storage | Test email provider | admin | OK | /settings/integrations/test-email |
| admin | /settings/integrations/storage | AI Intelligence & HR assistant | admin | OK | /settings/integrations/ai |
| admin | /settings/integrations/storage | E-sign | admin | OK | /settings/integrations/esign |
| admin | /settings/integrations/storage | Calendars & meetings | admin | OK | /settings/integrations/calendars |
| admin | /settings/integrations/storage | Maps | admin | OK | /settings/integrations/maps |
| admin | /settings/integrations/storage | File storage | admin | OK | already on this page |
| admin | /settings/integrations/storage | Job boards | admin | OK | /settings/integrations/job-boards |
| admin | /settings/integrations/job-boards | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/integrations/job-boards | All settings | admin | OK | /settings |
| admin | /settings/integrations/job-boards | All connected services | admin | OK | /settings/integrations/connections |
| admin | /settings/integrations/job-boards | Test email provider | admin | OK | /settings/integrations/test-email |
| admin | /settings/integrations/job-boards | AI Intelligence & HR assistant | admin | OK | /settings/integrations/ai |
| admin | /settings/integrations/job-boards | E-sign | admin | OK | /settings/integrations/esign |
| admin | /settings/integrations/job-boards | Calendars & meetings | admin | OK | /settings/integrations/calendars |
| admin | /settings/integrations/job-boards | Maps | admin | OK | /settings/integrations/maps |
| admin | /settings/integrations/job-boards | File storage | admin | OK | /settings/integrations/storage |
| admin | /settings/integrations/job-boards | Job boards | admin | OK | already on this page |
| admin | /settings/integrations/job-boards | Upload resumes from LinkedIn | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/integrations/job-boards | Upload resumes from Naukri | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/integrations/job-boards | Upload resumes from Indeed | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/integrations/job-boards | Upload resumes from Monster | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/integrations/job-boards | Upload resumes from Shine | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/automation/approvals | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/automation/approvals | All settings | admin | OK | /settings |
| admin | /settings/automation/approvals | Approval steps | admin | OK |  |
| admin | /settings/data/fields | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/data/fields | All settings | admin | OK | /settings |
| admin | /settings/data/fields | Custom fields | admin | OK |  |
| admin | /settings/data/fields | Drop-down lists | admin | OK | /settings/data/lists |
| admin | /settings/data/fields | Imports & exports | admin | OK | /settings/data/imports |
| admin | /settings/data/fields | Sample files | admin | OK | /settings/data/samples |
| admin | /settings/data/fields | Data retention & consent | admin | OK | /settings/data/privacy |
| admin | /settings/data/fields | Audit log | admin | OK | /settings/data/audit |
| admin | /settings/data/fields | System health | admin | OK | /settings/data/health |
| admin | /settings/data/fields | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/data/fields | candidate | admin | skipped | not on the page after reload |
| admin | /settings/data/fields | text | admin | skipped | not on the page after reload |
| admin | /settings/data/lists | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/data/lists | All settings | admin | OK | /settings |
| admin | /settings/data/lists | Custom fields | admin | OK | /settings/data/fields |
| admin | /settings/data/lists | Drop-down lists | admin | OK | already on this page |
| admin | /settings/data/lists | Imports & exports | admin | OK | /settings/data/imports |
| admin | /settings/data/lists | Sample files | admin | OK | /settings/data/samples |
| admin | /settings/data/lists | Data retention & consent | admin | OK | /settings/data/privacy |
| admin | /settings/data/lists | Audit log | admin | OK | /settings/data/audit |
| admin | /settings/data/lists | System health | admin | OK | /settings/data/health |
| admin | /settings/data/lists | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/data/lists | Asset Category | admin | skipped | not on the page after reload |
| admin | /settings/data/numbering | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/data/numbering | All settings | admin | OK | /settings |
| admin | /settings/data/numbering | Custom fields | admin | OK | /settings/data/fields |
| admin | /settings/data/numbering | Drop-down lists | admin | OK | /settings/data/lists |
| admin | /settings/data/numbering | Imports & exports | admin | OK | /settings/data/imports |
| admin | /settings/data/numbering | Sample files | admin | OK | /settings/data/samples |
| admin | /settings/data/numbering | Data retention & consent | admin | OK | /settings/data/privacy |
| admin | /settings/data/numbering | Audit log | admin | OK | /settings/data/audit |
| admin | /settings/data/numbering | System health | admin | OK | /settings/data/health |
| admin | /settings/data/numbering | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/data/numbering | Numbering | admin | OK | already on this page |
| admin | /settings/data/imports | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/data/imports | All settings | admin | OK | /settings |
| admin | /settings/data/imports | Custom fields | admin | OK | /settings/data/fields |
| admin | /settings/data/imports | Drop-down lists | admin | OK | /settings/data/lists |
| admin | /settings/data/imports | Imports & exports | admin | OK | already on this page |
| admin | /settings/data/imports | Sample files | admin | OK | /settings/data/samples |
| admin | /settings/data/imports | Data retention & consent | admin | OK | /settings/data/privacy |
| admin | /settings/data/imports | Audit log | admin | OK | /settings/data/audit |
| admin | /settings/data/imports | System health | admin | OK | /settings/data/health |
| admin | /settings/data/imports | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/data/imports | Open | admin | OK | /candidates/import |
| admin | /settings/data/imports | Open | admin | OK | /employees?import=1 |
| admin | /settings/data/imports | Open | admin | OK | /reports |
| admin | /settings/data/imports | Download sample files | admin | OK | /settings/data/samples |
| admin | /settings/data/imports | Choose tracker (.xlsx) | admin | OK |  |
| admin | /settings/data/imports | Download sample file | admin | OK |  |
| admin | /settings/data/samples | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/data/samples | All settings | admin | OK | /settings |
| admin | /settings/data/samples | Custom fields | admin | OK | /settings/data/fields |
| admin | /settings/data/samples | Drop-down lists | admin | OK | /settings/data/lists |
| admin | /settings/data/samples | Imports & exports | admin | OK | /settings/data/imports |
| admin | /settings/data/samples | Sample files | admin | OK | already on this page |
| admin | /settings/data/samples | Data retention & consent | admin | OK | /settings/data/privacy |
| admin | /settings/data/samples | Audit log | admin | OK | /settings/data/audit |
| admin | /settings/data/samples | System health | admin | OK | /settings/data/health |
| admin | /settings/data/samples | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/data/samples | Download PDF | admin | OK |  |
| admin | /settings/data/privacy | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/data/privacy | All settings | admin | OK | /settings |
| admin | /settings/data/privacy | Custom fields | admin | OK | /settings/data/fields |
| admin | /settings/data/privacy | Drop-down lists | admin | OK | /settings/data/lists |
| admin | /settings/data/privacy | Imports & exports | admin | OK | /settings/data/imports |
| admin | /settings/data/privacy | Sample files | admin | OK | /settings/data/samples |
| admin | /settings/data/privacy | Data retention & consent | admin | OK | already on this page |
| admin | /settings/data/privacy | Audit log | admin | OK | /settings/data/audit |
| admin | /settings/data/privacy | System health | admin | OK | /settings/data/health |
| admin | /settings/data/privacy | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/billing/usage | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/billing/usage | All settings | admin | OK | /settings |
| admin | /settings/billing/usage | Plan & usage | admin | OK |  |
| admin | /settings/advanced/all | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/advanced/all | All settings | admin | OK | /settings |
| admin | /settings/advanced/all | All settings | admin | OK |  |
| admin | /settings/advanced/all | Licence | admin | OK | /settings/advanced/licence |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Don't start page tours automatically ("Show me how" still re |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Master switch for every AI feature in your organisation. - h |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: How many units of your AI currency one unit of another curre |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Remove personal identifiers before text is sent to an AI mod |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: The Claude models people can pick from for each AI feature.  |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Bedrock model id or inference-profile ARN for any model whos |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: The currency AI costs are shown in. - history |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: The model tried when the default model is busy or fails. - h |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Where AI calls go: Anthropic directly, or Claude through Ama |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: The most AI tokens the whole company may use in a month. 0 = |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: What happens at a limit for each module or the company: bloc |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: The most AI tokens one person may use in a day. 0 = no limit |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Model used to rank candidates for a job. - history |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Model used to suggest interview questions. - history |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Model used to draft offer letters. - history |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Model used to score resumes against jobs. - history |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Allow aggregate diversity reporting. Off by default. - histo |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Your recruiting spend this year, used to compute cost-per-hi |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: If set, sign-in is only allowed from these IP ranges. - hist |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Failed sign-ins allowed before the account locks. - history |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Force a password change after this many days (0 = never). -  |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Minimum password length. - history |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: How long 'stay signed in' lasts. - history |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: BGV agent: assigns a vendor when BGV starts (rule) and reads |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Daily briefing: each morning every HR user gets 'what needs  |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Documents agent: checks submitted joining documents and appr |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Exit agent: prepares the HR approval of each resignation (la |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Offer agent: after BGV passes, offers three joining dates (r |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: RULE: send the BGV to your fastest active BGV vendor automat |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: RULE: approve joining documents automatically when all are i |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: First joining date offered, in days after BGV passed (the ca |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: RULE: on the joining day, record the joining automatically w |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: RULE: shortlist automatically when the screening score is at |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Scheduling agent: after a shortlist, makes sure interview ti |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: When the shortlist rule is off, the Screening agent prepares |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: An open job with fewer strong candidates than this gets a so |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: How long something may wait before the watchdog acts or tell |
| admin | /settings/advanced/all | Edit | admin | OK |  |
| admin | /settings/advanced/all | History | admin | OK | opened dialog: Don't let a new hire become an employee until background che |
| admin | /settings/advanced/licence | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/advanced/licence | All settings | admin | OK | /settings |
| admin | /settings/advanced/licence | All settings | admin | OK | /settings/advanced/all |
| admin | /settings/advanced/licence | Licence | admin | OK | already on this page |
| admin | /settings/advanced/licence | Choose ctd_config.json | admin | OK |  |
| admin | /settings/advanced/licence | Choose ctd_config.json.sig | admin | OK |  |
| admin | /setup | Company details | recruiter | OK | /setup?step=company |
| admin | /setup | 2 Company & offices | recruiter | skipped | not on the page after reload |
| admin | /setup | Logo & colours | recruiter | OK | /setup?step=branding |
| admin | /setup | 4 Connect your mailbox | recruiter | skipped | not on the page after reload |
| admin | /setup | Choose what you use | recruiter | OK | /setup?step=modules |
| admin | /setup | More options (departments, positions) | recruiter | OK | /settings/onboarding/org |
| admin | /settings | Show me how | recruiter | OK | opened dialog: How this page works |
| admin | /settings | Company Profile, branding & logo, offices, languages, welcome video | recruiter | OK | /settings/company/profile |
| admin | /settings | People & access Users, roles & permissions, 2-step verification, sign-in | recruiter | OK | /settings/people/users |
| admin | /settings | Hiring Hiring stages, screening & AI scoring, interviews, offers, checks, career | recruiter | skipped | not on the page after reload |
| admin | /settings | Onboarding & employees Onboarding plans, documents & letters, employee fields, o | recruiter | skipped | not on the page after reload |
| admin | /settings | Communication Mailboxes, email templates, when emails are sent, sent messages | recruiter | OK | /settings/communication/mailboxes |
| admin | /settings | Integrations AI Intelligence, e-sign, maps, file storage, calendars & meetings | recruiter | OK | /settings/integrations/connections |
| admin | /settings | Automation Who approves what, and in which order | recruiter | OK | /settings/automation/approvals |
| admin | /settings | Data & privacy Custom fields, imports & exports, sample files, retention, consen | recruiter | skipped | not on the page after reload |
| admin | /settings | Billing & licence Your plan, employees counted, usage | recruiter | OK | /settings/billing/usage |
| admin | /settings | Advanced Every setting in one long list - for experts | recruiter | OK | /settings/advanced/all |
| admin | /developers | API reference | recruiter | OK | new tab: http://sandbox.localhost:8010/api/public/v1/docs |
| admin | /developers | Revoke | recruiter | skipped | changes data - not clicked on the crawl |
| admin | /developers | Show as table | recruiter | OK |  |
| admin | /developers | Send test ping | recruiter | skipped | changes data - not clicked on the crawl |
| admin | /developers | Delivery log | recruiter | OK | opened dialog: Delivery log |
| admin | /setup | Company details | employee | OK | /setup?step=company |
| admin | /setup | 2 Company & offices | employee | skipped | not on the page after reload |
| admin | /setup | Logo & colours | employee | OK | /setup?step=branding |
| admin | /setup | 4 Connect your mailbox | employee | skipped | not on the page after reload |
| admin | /setup | Choose what you use | employee | OK | /setup?step=modules |
| admin | /setup | More options (departments, positions) | employee | OK | /settings/onboarding/org |
| admin | /settings | Show me how | employee | OK | opened dialog: How this page works |
| admin | /settings | Company Profile, branding & logo, offices, languages, welcome video | employee | OK | /settings/company/profile |
| admin | /settings | People & access Users, roles & permissions, 2-step verification, sign-in | employee | OK | /settings/people/users |
| admin | /settings | Hiring Hiring stages, screening & AI scoring, interviews, offers, checks, career | employee | skipped | not on the page after reload |
| admin | /settings | Onboarding & employees Onboarding plans, documents & letters, employee fields, o | employee | skipped | not on the page after reload |
| admin | /settings | Communication Mailboxes, email templates, when emails are sent, sent messages | employee | OK | /settings/communication/mailboxes |
| admin | /settings | Integrations AI Intelligence, e-sign, maps, file storage, calendars & meetings | employee | OK | /settings/integrations/connections |
| admin | /settings | Automation Who approves what, and in which order | employee | OK | /settings/automation/approvals |
| admin | /settings | Data & privacy Custom fields, imports & exports, sample files, retention, consen | employee | skipped | not on the page after reload |
| admin | /settings | Billing & licence Your plan, employees counted, usage | employee | OK | /settings/billing/usage |
| admin | /settings | Advanced Every setting in one long list - for experts | employee | OK | /settings/advanced/all |
| admin | /developers | API reference | employee | OK | new tab: http://sandbox.localhost:8010/api/public/v1/docs |
| admin | /developers | Revoke | employee | skipped | changes data - not clicked on the crawl |
| admin | /developers | Show as table | employee | OK |  |
| admin | /developers | Send test ping | employee | skipped | changes data - not clicked on the crawl |
| admin | /developers | Delivery log | employee | OK | opened dialog: Delivery log |
| admin | /settings/people/roles | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/people/roles | All settings | admin | OK | /settings |
| admin | /settings/people/roles | Users & their roles | admin | OK | /settings/people/users |
| admin | /settings/people/roles | Roles & permissions | admin | OK | already on this page |
| admin | /settings/people/roles | Sign-in & passwords | admin | OK | /settings/people/signin |
| admin | /settings/people/roles | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Admin & facilities - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Agency Recruiter - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Auditor - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Candidate - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Employee - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Finance - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Helpdesk Agent - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Hiring Manager - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: HR Admin - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: HRBP - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Interviewer - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: IT - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Manager - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Recruiter - raw key "screening.view" |
| admin | /settings/people/roles | Edit permissions | admin | error | opened dialog: Super Admin - raw key "screening.view" |
| admin | /settings/onboarding/exit-interview | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/onboarding/exit-interview | All settings | admin | OK | /settings |
| admin | /settings/onboarding/exit-interview | Employee ID | admin | OK | /settings/onboarding/employee-id |
| admin | /settings/onboarding/exit-interview | Employee rules | admin | OK | /settings/onboarding/employee-rules |
| admin | /settings/onboarding/exit-interview | Exit interview | admin | OK | already on this page |
| admin | /settings/onboarding/exit-interview | Exit checklist | admin | OK | /settings/onboarding/exit-checklist |
| admin | /settings/onboarding/exit-interview | After exit | admin | OK | /settings/onboarding/after-exit |
| admin | /settings/onboarding/exit-interview | Letters | admin | OK | /settings/onboarding/letters |
| admin | /settings/onboarding/exit-interview | Employee fields | admin | OK | /settings/onboarding/fields |
| admin | /settings/onboarding/exit-interview | Org structure | admin | OK | /settings/onboarding/org |
| admin | /settings/onboarding/exit-interview | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-interview | Move down | admin | OK |  |
| admin | /settings/onboarding/exit-interview | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-interview | Text answer | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-interview | Move up | admin | skipped | greyed out at this moment (by an earlier click on this page) |
| admin | /settings/onboarding/exit-interview | Move down | admin | OK |  |
| admin | /settings/onboarding/exit-interview | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-interview | Text answer | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-interview | Move up | admin | OK |  |
| admin | /settings/onboarding/exit-interview | Move down | admin | OK |  |
| admin | /settings/onboarding/exit-interview | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-interview | Text answer | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-interview | Move up | admin | OK |  |
| admin | /settings/onboarding/exit-interview | Move down | admin | OK |  |
| admin | /settings/onboarding/exit-interview | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-interview | Stars (1-5) | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-interview | Move up | admin | OK |  |
| admin | /settings/onboarding/exit-interview | Move down | admin | OK |  |
| admin | /settings/onboarding/exit-interview | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-interview | Yes / Maybe / No | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-interview | Move up | admin | OK |  |
| admin | /settings/onboarding/exit-interview | Remove | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/onboarding/exit-interview | Yes / Maybe / No | admin | skipped | not on the page after reload |
| admin | /settings/onboarding/exit-interview | + Add question | admin | OK |  |
| admin | /settings/onboarding/exit-interview | Save | admin | skipped | greyed out at this moment (by an earlier click on this page) |
| admin | /settings/integrations/ai | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/integrations/ai | All settings | admin | OK | /settings |
| admin | /settings/integrations/ai | All connected services | admin | OK | /settings/integrations/connections |
| admin | /settings/integrations/ai | Test email provider | admin | OK | /settings/integrations/test-email |
| admin | /settings/integrations/ai | AI Intelligence & HR assistant | admin | OK | already on this page |
| admin | /settings/integrations/ai | E-sign | admin | OK | /settings/integrations/esign |
| admin | /settings/integrations/ai | Calendars & meetings | admin | OK | /settings/integrations/calendars |
| admin | /settings/integrations/ai | Maps | admin | OK | /settings/integrations/maps |
| admin | /settings/integrations/ai | File storage | admin | OK | /settings/integrations/storage |
| admin | /settings/integrations/ai | Job boards | admin | OK | /settings/integrations/job-boards |
| admin | /settings/integrations/ai | Anthropic Claude (direct) | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | Test | admin | OK |  |
| admin | /settings/integrations/ai | Disconnect | admin | skipped | changes data - not clicked on the crawl |
| admin | /settings/integrations/ai | claude-sonnet-5 | admin | OK | dropdown: 4 options |
| admin | /settings/integrations/ai | claude-haiku-4-5 | admin | OK | dropdown: 4 options |
| admin | /settings/integrations/ai | claude-opus-5-5 | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/integrations/ai | claude-opus-5-5 | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/integrations/ai | claude-sonnet-5 | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/integrations/ai | claude-fable-5-1 | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/integrations/ai | claude-haiku-4-5 | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/integrations/ai | claude-haiku-4-5 | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/integrations/ai | claude-haiku-4-5 | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/integrations/ai | claude-haiku-4-5 | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/integrations/ai | claude-haiku-4-5 | admin | skipped | dropdown inside a row saves that row's data when picked - not clicked |
| admin | /settings/integrations/ai | Block AI (friendly message) | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | Block AI (friendly message) | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | Block AI (friendly message) | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | Block AI (friendly message) | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | Block AI (friendly message) | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | Block AI (friendly message) | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | Block AI (friendly message) | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | Edit | admin | OK |  |
| admin | /settings/integrations/ai | History | admin | OK | opened dialog: Helpdesk category used when HR Copilot hands a question to a |
| admin | /settings/integrations/ai | Edit | admin | OK |  |
| admin | /settings/integrations/ai | History | admin | OK | opened dialog: Below this match confidence Copilot hands over instead of an |
| admin | /settings/integrations/ai | Edit | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | History | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | Edit | admin | skipped | not on the page after reload |
| admin | /settings/integrations/ai | History | admin | skipped | not on the page after reload |
| admin | /settings/data/health | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/data/health | All settings | admin | OK | /settings |
| admin | /settings/data/health | Custom fields | admin | OK | /settings/data/fields |
| admin | /settings/data/health | Drop-down lists | admin | OK | /settings/data/lists |
| admin | /settings/data/health | Imports & exports | admin | OK | /settings/data/imports |
| admin | /settings/data/health | Sample files | admin | OK | /settings/data/samples |
| admin | /settings/data/health | Data retention & consent | admin | OK | /settings/data/privacy |
| admin | /settings/data/health | Audit log | admin | OK | /settings/data/audit |
| admin | /settings/data/health | System health | admin | OK | already on this page |
| admin | /settings/data/health | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/data/health | Check again | admin | OK |  |
| admin | /settings/data/health | Fix the mailbox | admin | OK | /settings/communication/mailboxes |
| admin | /settings/data/health | Open storage settings | admin | OK | /settings/integrations/connections |
| admin | /settings/data/health | Set public address | admin | OK | /settings/company/profile |
| today | /me | Request a change | admin | OK | opened dialog: Request a change to your details |
| today | /me | My interviews | admin | OK | /interviews/my |
| today | /me | Resign | admin | OK | /exits |
| today | /me | Personal | admin | OK |  |
| today | /me | Job | admin | OK |  |
| today | /me | Documents & letters (0) | admin | OK |  |
| today | /me | Assets (0) | admin | OK |  |
| today | /me | My change requests (0) | admin | OK |  |
| today | /interviews/my | Show me how | admin | OK | opened dialog: How this page works |
| today | /interviews/my | My availability | admin | OK | /interviews/availability |
| today | /interviews/my | Refresh | admin | OK |  |
| today | /interviews/my | List | admin | OK |  |
| today | /interviews/my | Calendar | admin | OK |  |
| today | /interviews/my | Coming up (0) | admin | OK |  |
| today | /interviews/my | Needs my feedback (0) | admin | OK |  |
| today | /interviews/my | Done (0) | admin | OK |  |
| today | /interviews/my | See all interviews | admin | OK | /interviews/list |
| today | /me | Request a change | recruiter | OK | opened dialog: Request a change to your details |
| today | /me | My interviews | recruiter | OK | /interviews/my |
| today | /me | Resign | recruiter | OK | /exits |
| today | /me | Personal | recruiter | OK |  |
| today | /me | Job | recruiter | OK |  |
| today | /me | Documents & letters (0) | recruiter | OK |  |
| today | /me | Assets (0) | recruiter | OK |  |
| today | /me | My change requests (0) | recruiter | OK |  |
| today | /interviews/my | Show me how | recruiter | OK | opened dialog: How this page works |
| today | /interviews/my | My availability | recruiter | OK | /interviews/availability |
| today | /interviews/my | Refresh | recruiter | OK |  |
| today | /interviews/my | List | recruiter | OK |  |
| today | /interviews/my | Calendar | recruiter | OK |  |
| today | /interviews/my | Coming up (0) | recruiter | OK |  |
| today | /interviews/my | Needs my feedback (0) | recruiter | OK |  |
| today | /interviews/my | Done (0) | recruiter | OK |  |
| today | /interviews/my | See all interviews | recruiter | OK | /interviews/list |
| today | /interviews/my | Show me how | hiring_manager | OK | opened dialog: How this page works |
| today | /interviews/my | My availability | hiring_manager | OK | /interviews/availability |
| today | /interviews/my | Refresh | hiring_manager | OK |  |
| today | /interviews/my | List | hiring_manager | OK |  |
| today | /interviews/my | Calendar | hiring_manager | OK |  |
| today | /interviews/my | Coming up (0) | hiring_manager | OK |  |
| today | /interviews/my | Needs my feedback (0) | hiring_manager | OK |  |
| today | /interviews/my | Done (0) | hiring_manager | OK |  |
| today | /interviews/my | See all interviews | hiring_manager | OK | /interviews/list |
| today | /interviews/my | Show me how | interviewer | OK | opened dialog: How this page works |
| today | /interviews/my | My availability | interviewer | OK | /interviews/availability |
| today | /interviews/my | Refresh | interviewer | OK |  |
| today | /interviews/my | List | interviewer | OK |  |
| today | /interviews/my | Calendar | interviewer | OK |  |
| today | /interviews/my | Coming up (0) | interviewer | OK |  |
| today | /interviews/my | Needs my feedback (0) | interviewer | OK |  |
| today | /interviews/my | Done (0) | interviewer | OK |  |
| today | /me | Request a change | employee | OK | opened dialog: Request a change to your details |
| today | /me | My interviews | employee | OK | /interviews/my |
| today | /me | Resign | employee | OK | /exits |
| today | /me | Personal | employee | OK |  |
| today | /me | Job | employee | OK |  |
| today | /me | Documents & letters (0) | employee | OK |  |
| today | /me | Assets (0) | employee | OK |  |
| today | /me | My change requests (0) | employee | OK |  |
| today | /interviews/my | Show me how | employee | OK | opened dialog: How this page works |
| today | /interviews/my | My availability | employee | OK | /interviews/availability |
| today | /interviews/my | Refresh | employee | OK |  |
| today | /interviews/my | List | employee | OK |  |
| today | /interviews/my | Calendar | employee | OK |  |
| today | /interviews/my | Coming up (0) | employee | OK |  |
| today | /interviews/my | Needs my feedback (0) | employee | OK |  |
| today | /interviews/my | Done (0) | employee | OK |  |
| today | /interviews/my | See all interviews | employee | OK | /interviews/list |
| hiring | /candidates/recycle-bin | Candidates | admin | OK |  |
| hiring | /candidates/recycle-bin | Jobs | admin | OK |  |
| hiring | /candidates/recycle-bin | Candidates | recruiter | OK |  |
| hiring | /candidates/recycle-bin | Jobs | recruiter | OK |  |
| hiring | /candidates/recycle-bin | Candidates | employee | OK |  |
| hiring | /candidates/recycle-bin | Jobs | employee | OK |  |
| admin | /settings/data/audit | Show me how | admin | OK | opened dialog: How this page works |
| admin | /settings/data/audit | All settings | admin | OK | /settings |
| admin | /settings/data/audit | Custom fields | admin | OK | /settings/data/fields |
| admin | /settings/data/audit | Drop-down lists | admin | OK | /settings/data/lists |
| admin | /settings/data/audit | Imports & exports | admin | OK | /settings/data/imports |
| admin | /settings/data/audit | Sample files | admin | OK | /settings/data/samples |
| admin | /settings/data/audit | Data retention & consent | admin | OK | /settings/data/privacy |
| admin | /settings/data/audit | Audit log | admin | OK | already on this page |
| admin | /settings/data/audit | System health | admin | OK | /settings/data/health |
| admin | /settings/data/audit | ADVANCED | admin | skipped | not on the page after reload |
| admin | /settings/data/audit | Everything | admin | OK |  |
| admin | /settings/data/audit | Scoring | admin | OK |  |
| admin | /settings/data/audit | Offers | admin | OK |  |
| admin | /settings/data/audit | Shortlisting | admin | OK |  |
| admin | /settings/data/audit | Settings | admin | OK |  |
| admin | /settings/data/audit | Candidates | admin | OK |  |
| admin | /settings/data/audit | Access | admin | OK |  |
| admin | /settings/data/audit | Export CSV | admin | OK |  |
| admin | /settings/data/audit | page 1 | admin | skipped | not on the page after reload |
| admin | /settings/data/audit | Go to page 2 | admin | skipped | not on the page after reload |
| admin | /settings/data/audit | Go to next page | admin | skipped | not on the page after reload |
| hiring | /screening/dashboard | Show me how | admin | OK | opened dialog: How this page works |
| hiring | /screening/dashboard | Refresh | admin | OK |  |
| hiring | /screening/dashboard | Review candidates | admin | OK | /screening/list |
| hiring | /screening/dashboard | Open scoring rules | admin | OK | /settings/hiring/scoring |
| hiring | /screening/dashboard | Last month | admin | skipped | not on the page after reload |
| hiring | /screening/dashboard | 0 Waiting for a score | admin | OK | /screening/list |
| hiring | /screening/dashboard | 0 Waiting for a rank | admin | OK | /screening/list |
| hiring | /screening/dashboard | Upload a job description | admin | skipped | changes data - not clicked on the crawl |
| hiring | /screening/dashboard | Show me how | recruiter | OK | opened dialog: How this page works |
| hiring | /screening/dashboard | Refresh | recruiter | OK |  |
| hiring | /screening/dashboard | Review candidates | recruiter | OK | /screening/list |
| hiring | /screening/dashboard | Open scoring rules | recruiter | OK | /settings/hiring/scoring |
| hiring | /screening/dashboard | Last month | recruiter | skipped | not on the page after reload |
| hiring | /screening/dashboard | 0 Waiting for a score | recruiter | OK | /screening/list |
| hiring | /screening/dashboard | 0 Waiting for a rank | recruiter | OK | /screening/list |
| hiring | /screening/dashboard | Upload a job description | recruiter | skipped | changes data - not clicked on the crawl |
| hiring | /screening/dashboard | Show me how | hiring_manager | OK | opened dialog: How this page works |
| hiring | /screening/dashboard | Refresh | hiring_manager | OK |  |
| hiring | /screening/dashboard | Review candidates | hiring_manager | OK | /screening/list |
| hiring | /screening/dashboard | Open scoring rules | hiring_manager | OK | /settings/hiring/scoring |
| hiring | /screening/dashboard | Last month | hiring_manager | skipped | not on the page after reload |
| hiring | /screening/dashboard | 0 Waiting for a score | hiring_manager | OK | /screening/list |
| hiring | /screening/dashboard | 0 Waiting for a rank | hiring_manager | OK | /screening/list |
| hiring | /screening/dashboard | Show me how | employee | OK | opened dialog: How this page works |
| hiring | /screening/dashboard | Refresh | employee | OK |  |
| hiring | /screening/dashboard | Review candidates | employee | OK | /screening/list |
| hiring | /screening/dashboard | Open scoring rules | employee | OK | /settings/hiring/scoring |
| hiring | /screening/dashboard | Last month | employee | skipped | not on the page after reload |
| hiring | /screening/dashboard | 0 Waiting for a score | employee | OK | /screening/list |
| hiring | /screening/dashboard | 0 Waiting for a rank | employee | OK | /screening/list |
| hiring | /screening/dashboard | Upload a job description | employee | skipped | changes data - not clicked on the crawl |
| menu | (menu) | Home | hiring_manager | OK | / |
| menu | (menu) | My approvals | hiring_manager | OK | /approvals |
| menu | (menu) | HR agents | hiring_manager | OK | /autopilot |
| menu | (menu) | Jobs | hiring_manager | OK | /jobs |
| menu | (menu) | Candidate emails | hiring_manager | OK | /hr-inbox |
| menu | (menu) | Agencies | hiring_manager | OK | /agencies |
| menu | (menu) | All reports | hiring_manager | OK | /reports |

## Every page

| Area | Page | Role | Lang | Result | Heading |
|---|---|---|---|---|---|
| menu | / | admin | en | OK | Good afternoon, sandbox.admin@example.com |
| menu | /approvals | admin | en | OK | My approvals |
| menu | /me | admin | en | OK | My profile |
| menu | /autopilot | admin | en | OK | HR agents |
| menu | /jobs | admin | en | OK | Jobs |
| menu | /candidates/dashboard | admin | en | OK | Candidates |
| menu | /candidates/list | admin | en | OK | All candidates |
| menu | /candidates/import | admin | en | OK | Import candidates |
| menu | /candidates/recycle-bin | admin | en | OK | Recycle bin |
| menu | /hr-inbox | admin | en | OK | Candidate emails |
| menu | /agencies | admin | en | OK | Recruitment agencies |
| menu | /employees | admin | en | OK | Employees |
| menu | /genai-usage | admin | en | OK | AI Intelligence usage |
| menu | /setup | admin | en | OK | Set up your company |
| menu | /settings | admin | en | OK | Settings |
| menu | /developers | admin | en | OK | Developers |
| menu | /screening/dashboard | admin | en | OK | Screening |
| menu | /screening/list | admin | en | OK | Screening list |
| menu | /shortlisting/dashboard | admin | en | OK | Shortlisting |
| menu | /shortlisting/list | admin | en | OK | Shortlisting |
| menu | /interviews/dashboard | admin | en | OK | Interviews |
| menu | /interviews/list | admin | en | OK | All interviews |
| menu | /interviews/my | admin | en | OK | My interviews |
| menu | /interviews/availability | admin | en | OK | My availability |
| menu | /interviews/interviewers | admin | en | OK | Interviewers & pools |
| menu | /reports | admin | en | check | Reports |
| menu | / | recruiter | en | OK | Good afternoon, E2E |
| menu | /approvals | recruiter | en | OK | My approvals |
| menu | /me | recruiter | en | OK | My profile |
| menu | /autopilot | recruiter | en | OK | HR agents |
| menu | /jobs | recruiter | en | OK | Jobs |
| menu | /candidates/dashboard | recruiter | en | OK | Candidates |
| menu | /candidates/list | recruiter | en | OK | All candidates |
| menu | /candidates/import | recruiter | en | OK | Import candidates |
| menu | /candidates/recycle-bin | recruiter | en | OK | Recycle bin |
| menu | /hr-inbox | recruiter | en | OK | Candidate emails |
| menu | /agencies | recruiter | en | OK | Recruitment agencies |
| menu | /employees | recruiter | en | OK | Employees |
| menu | /genai-usage | recruiter | en | OK | AI Intelligence usage |
| menu | /setup | recruiter | en | OK | Set up your company |
| menu | /settings | recruiter | en | OK | Settings |
| menu | /developers | recruiter | en | OK | Developers |
| menu | /screening/dashboard | recruiter | en | OK | Screening |
| menu | /screening/list | recruiter | en | OK | Screening list |
| menu | /shortlisting/dashboard | recruiter | en | OK | Shortlisting |
| menu | /shortlisting/list | recruiter | en | OK | Shortlisting |
| menu | /interviews/dashboard | recruiter | en | OK | Interviews |
| menu | /interviews/list | recruiter | en | OK | All interviews |
| menu | /interviews/my | recruiter | en | OK | My interviews |
| menu | /interviews/availability | recruiter | en | OK | My availability |
| menu | /interviews/interviewers | recruiter | en | OK | Interviewers & pools |
| menu | /reports | recruiter | en | check | Reports |
| menu | / | interviewer | en | OK | Good afternoon, E2E |
| menu | /approvals | interviewer | en | OK | My approvals |
| menu | /interviews/my | interviewer | en | OK | My interviews |
| menu | /interviews/availability | interviewer | en | OK | My availability |
| menu | / | employee | en | OK | Good afternoon, sandbox.admin@example.com |
| menu | /approvals | employee | en | OK | My approvals |
| menu | /me | employee | en | OK | My profile |
| menu | /autopilot | employee | en | OK | HR agents |
| menu | /jobs | employee | en | OK | Jobs |
| menu | /candidates/dashboard | employee | en | OK | Candidates |
| menu | /candidates/list | employee | en | OK | All candidates |
| menu | /candidates/import | employee | en | OK | Import candidates |
| menu | /candidates/recycle-bin | employee | en | OK | Recycle bin |
| menu | /hr-inbox | employee | en | OK | Candidate emails |
| menu | /agencies | employee | en | OK | Recruitment agencies |
| menu | /employees | employee | en | OK | Employees |
| menu | /genai-usage | employee | en | OK | AI Intelligence usage |
| menu | /setup | employee | en | OK | Set up your company |
| menu | /settings | employee | en | OK | Settings |
| menu | /developers | employee | en | OK | Developers |
| menu | /screening/dashboard | employee | en | OK | Screening |
| menu | /screening/list | employee | en | OK | Screening list |
| menu | /shortlisting/dashboard | employee | en | OK | Shortlisting |
| menu | /shortlisting/list | employee | en | OK | Shortlisting |
| menu | /interviews/dashboard | employee | en | OK | Interviews |
| menu | /interviews/list | employee | en | OK | All interviews |
| menu | /interviews/my | employee | en | OK | My interviews |
| menu | /interviews/availability | employee | en | OK | My availability |
| menu | /interviews/interviewers | employee | en | OK | Interviewers & pools |
| menu | /reports | employee | en | check | Reports |
| signed-out | /login | signed_out | en | OK | Sign in |
| signed-out | /forgot-password | signed_out | en | OK | Reset your password |
| signed-out | /set-password | signed_out | en | OK | Set your password |
| signed-out | /signup | signed_out | en | OK | Create your company |
| signed-out | /careers | signed_out | en | OK | Work with Sandbox |
| signed-out | /careers/privacy | signed_out | en | OK | Privacy notice for applicants |
| signed-out | /status/not-a-real-token | signed_out | en | check | This link isn't valid any more |
| signed-out | /bgv-vendor/not-a-real-token | signed_out | en | check |  |
| signed-out | /verify-letter/not-a-real-token | signed_out | en | OK |  |
| signed-out | /welcome/not-a-real-token | signed_out | en | OK |  |
| signed-out | /salary-details/not-a-real-token | signed_out | en | check | This link isn't valid |
| signed-out | /documents/not-a-real-token | signed_out | en | check |  |
| signed-out | /joining/not-a-real-token | signed_out | en | check |  |
| signed-out | /jobs | signed_out | en | OK | Sign in |
| phone | / | admin | en | OK | Good afternoon, sandbox.admin@example.com |
| phone | /approvals | admin | en | OK | My approvals |
| phone | /me | admin | en | OK | My profile |
| phone | /interviews/dashboard | admin | en | OK | Interviews |
| phone | /interviews/list | admin | en | OK | All interviews |
| phone | /interviews/my | admin | en | OK | My interviews |
| phone | /interviews/availability | admin | en | OK | My availability |
| phone | /interviews/interviewers | admin | en | OK | Interviewers & pools |
| phone | /jobs | admin | en | OK | Jobs |
| phone | /candidates/dashboard | admin | en | OK | Candidates |
| phone | /candidates/list | admin | en | OK | All candidates |
| phone | /candidates/import | admin | en | OK | Import candidates |
| phone | /candidates/recycle-bin | admin | en | OK | Recycle bin |
| phone | /hr-inbox | admin | en | OK | Candidate emails |
| phone | /agencies | admin | en | OK | Recruitment agencies |
| phone | /screening/list | admin | en | OK | Screening list |
| phone | /shortlisting/dashboard | admin | en | OK | Shortlisting |
| phone | /shortlisting/list | admin | en | OK | Shortlisting |
| phone | /employees | admin | en | OK | Employees |
| phone | /autopilot | admin | en | OK | HR agents |
| phone | /genai-usage | admin | en | OK | AI Intelligence usage |
| phone | /reports | admin | en | check | Reports |
| phone | /setup | admin | en | OK | Set up your company |
| phone | /settings | admin | en | OK | Settings |
| phone | /developers | admin | en | OK | Developers |
| phone | / | recruiter | en | OK | Good afternoon, E2E |
| phone | /approvals | recruiter | en | OK | My approvals |
| phone | /me | recruiter | en | OK | My profile |
| phone | /interviews/dashboard | recruiter | en | OK | Interviews |
| phone | /interviews/list | recruiter | en | OK | All interviews |
| phone | /interviews/my | recruiter | en | OK | My interviews |
| phone | /interviews/availability | recruiter | en | OK | My availability |
| phone | /interviews/interviewers | recruiter | en | OK | Interviewers & pools |
| phone | /jobs | recruiter | en | OK | Jobs |
| phone | /candidates/dashboard | recruiter | en | OK | Candidates |
| phone | /candidates/list | recruiter | en | OK | All candidates |
| phone | /candidates/import | recruiter | en | OK | Import candidates |
| phone | /candidates/recycle-bin | recruiter | en | OK | Recycle bin |
| phone | /hr-inbox | recruiter | en | OK | Candidate emails |
| phone | /agencies | recruiter | en | OK | Recruitment agencies |
| phone | /screening/list | recruiter | en | OK | Screening list |
| phone | /shortlisting/dashboard | recruiter | en | OK | Shortlisting |
| phone | /shortlisting/list | recruiter | en | OK | Shortlisting |
| phone | /employees | recruiter | en | OK | Employees |
| phone | /autopilot | recruiter | en | OK | HR agents |
| phone | /genai-usage | recruiter | en | OK | AI Intelligence usage |
| phone | /reports | recruiter | en | check | Reports |
| phone | /setup | recruiter | en | OK | Set up your company |
| phone | /settings | recruiter | en | OK | Settings |
| phone | /developers | recruiter | en | OK | Developers |
| phone | / | hiring_manager | en | OK | Good afternoon, E2E |
| phone | /approvals | hiring_manager | en | OK | My approvals |
| phone | /interviews/dashboard | hiring_manager | en | OK | Interviews |
| phone | /interviews/list | hiring_manager | en | OK | All interviews |
| phone | /interviews/my | hiring_manager | en | OK | My interviews |
| phone | /interviews/availability | hiring_manager | en | OK | My availability |
| phone | /interviews/interviewers | hiring_manager | en | OK | Interviewers & pools |
| phone | /jobs | hiring_manager | en | OK | Jobs |
| phone | /candidates/dashboard | hiring_manager | en | OK | Candidates |
| phone | /candidates/list | hiring_manager | en | OK | All candidates |
| phone | /candidates/import | hiring_manager | en | OK | Import candidates |
| phone | /hr-inbox | hiring_manager | en | OK | Candidate emails |
| phone | /agencies | hiring_manager | en | OK | Recruitment agencies |
| phone | /screening/list | hiring_manager | en | OK | Screening list |
| phone | /shortlisting/dashboard | hiring_manager | en | OK | Shortlisting |
| phone | /shortlisting/list | hiring_manager | en | OK | Shortlisting |
| phone | /autopilot | hiring_manager | en | OK | HR agents |
| phone | /reports | hiring_manager | en | check | Reports |
| phone | / | interviewer | en | OK | Good afternoon, E2E |
| phone | /approvals | interviewer | en | OK | My approvals |
| phone | /interviews/my | interviewer | en | OK | My interviews |
| phone | /interviews/availability | interviewer | en | OK | My availability |
| phone | / | employee | en | OK | Good afternoon, sandbox.admin@example.com |
| phone | /approvals | employee | en | OK | My approvals |
| phone | /me | employee | en | OK | My profile |
| phone | /interviews/dashboard | employee | en | OK | Interviews |
| phone | /interviews/list | employee | en | OK | All interviews |
| phone | /interviews/my | employee | en | OK | My interviews |
| phone | /interviews/availability | employee | en | OK | My availability |
| phone | /interviews/interviewers | employee | en | OK | Interviewers & pools |
| phone | /jobs | employee | en | OK | Jobs |
| phone | /candidates/dashboard | employee | en | OK | Candidates |
| phone | /candidates/list | employee | en | OK | All candidates |
| phone | /candidates/import | employee | en | OK | Import candidates |
| phone | /candidates/recycle-bin | employee | en | OK | Recycle bin |
| phone | /hr-inbox | employee | en | OK | Candidate emails |
| phone | /agencies | employee | en | OK | Recruitment agencies |
| phone | /screening/list | employee | en | OK | Screening list |
| phone | /shortlisting/dashboard | employee | en | OK | Shortlisting |
| phone | /shortlisting/list | employee | en | OK | Shortlisting |
| phone | /employees | employee | en | OK | Employees |
| phone | /autopilot | employee | en | OK | HR agents |
| phone | /genai-usage | employee | en | OK | AI Intelligence usage |
| phone | /reports | employee | en | check | Reports |
| phone | /setup | employee | en | OK | Set up your company |
| phone | /settings | employee | en | OK | Settings |
| phone | /developers | employee | en | OK | Developers |
| phone | /login | signed_out | en | OK | Sign in |
| phone | /forgot-password | signed_out | en | OK | Reset your password |
| phone | /careers | signed_out | en | OK | Work with Sandbox |
| phone | /careers/privacy | signed_out | en | OK | Privacy notice for applicants |
| today | /approvals | admin | en | OK | My approvals |
| today | /interviews/dashboard | admin | en | OK | Interviews |
| today | /interviews/list | admin | en | OK | All interviews |
| today | /interviews/availability | admin | en | OK | My availability |
| today | /interviews/interviewers | admin | en | OK | Interviewers & pools |
| today | /approvals | recruiter | en | OK | My approvals |
| today | /interviews/dashboard | recruiter | en | OK | Interviews |
| today | /interviews/list | recruiter | en | OK | All interviews |
| today | /interviews/availability | recruiter | en | OK | My availability |
| today | /interviews/interviewers | recruiter | en | OK | Interviewers & pools |
| today | /approvals | hiring_manager | en | OK | My approvals |
| today | /interviews/dashboard | hiring_manager | en | OK | Interviews |
| today | /interviews/list | hiring_manager | en | OK | All interviews |
| today | /interviews/availability | hiring_manager | en | OK | My availability |
| today | /interviews/interviewers | hiring_manager | en | OK | Interviewers & pools |
| today | /approvals | interviewer | en | OK | My approvals |
| today | /interviews/availability | interviewer | en | OK | My availability |
| today | /approvals | employee | en | OK | My approvals |
| today | /interviews/dashboard | employee | en | OK | Interviews |
| today | /interviews/list | employee | en | OK | All interviews |
| today | /interviews/availability | employee | en | OK | My availability |
| today | /interviews/interviewers | employee | en | OK | Interviewers & pools |
| hiring | /jobs | admin | en | OK | Jobs |
| hiring | /candidates/dashboard | admin | en | OK | Candidates |
| hiring | /candidates/list | admin | en | OK | All candidates |
| hiring | /candidates/import | admin | en | OK | Import candidates |
| hiring | /hr-inbox | admin | en | OK | Candidate emails |
| hiring | /agencies | admin | en | OK | Recruitment agencies |
| hiring | /screening/list | admin | en | OK | Screening list |
| hiring | /shortlisting/dashboard | admin | en | OK | Shortlisting |
| hiring | /shortlisting/list | admin | en | OK | Shortlisting |
| hiring | /jobs | recruiter | en | OK | Jobs |
| hiring | /candidates/dashboard | recruiter | en | OK | Candidates |
| hiring | /candidates/list | recruiter | en | OK | All candidates |
| hiring | /candidates/import | recruiter | en | OK | Import candidates |
| hiring | /hr-inbox | recruiter | en | OK | Candidate emails |
| hiring | /agencies | recruiter | en | OK | Recruitment agencies |
| hiring | /screening/list | recruiter | en | OK | Screening list |
| hiring | /shortlisting/dashboard | recruiter | en | OK | Shortlisting |
| hiring | /shortlisting/list | recruiter | en | OK | Shortlisting |
| hiring | /jobs | hiring_manager | en | OK | Jobs |
| hiring | /candidates/dashboard | hiring_manager | en | OK | Candidates |
| hiring | /candidates/list | hiring_manager | en | OK | All candidates |
| hiring | /candidates/import | hiring_manager | en | OK | Import candidates |
| hiring | /hr-inbox | hiring_manager | en | OK | Candidate emails |
| hiring | /agencies | hiring_manager | en | OK | Recruitment agencies |
| hiring | /screening/list | hiring_manager | en | OK | Screening list |
| hiring | /shortlisting/dashboard | hiring_manager | en | OK | Shortlisting |
| hiring | /shortlisting/list | hiring_manager | en | OK | Shortlisting |
| hiring | /jobs | employee | en | OK | Jobs |
| hiring | /candidates/dashboard | employee | en | OK | Candidates |
| hiring | /candidates/list | employee | en | OK | All candidates |
| hiring | /candidates/import | employee | en | OK | Import candidates |
| hiring | /hr-inbox | employee | en | OK | Candidate emails |
| hiring | /agencies | employee | en | OK | Recruitment agencies |
| hiring | /screening/list | employee | en | OK | Screening list |
| hiring | /shortlisting/dashboard | employee | en | OK | Shortlisting |
| hiring | /shortlisting/list | employee | en | OK | Shortlisting |
| people | /employees | admin | en | OK | Employees |
| people | /employees | recruiter | en | OK | Employees |
| people | /employees | employee | en | OK | Employees |
| insights | /autopilot | admin | en | OK | HR agents |
| insights | /genai-usage | admin | en | OK | AI Intelligence usage |
| insights | /reports | admin | en | check | Reports |
| insights | /autopilot | recruiter | en | OK | HR agents |
| insights | /genai-usage | recruiter | en | OK | AI Intelligence usage |
| insights | /reports | recruiter | en | check | Reports |
| insights | /autopilot | hiring_manager | en | OK | HR agents |
| insights | /reports | hiring_manager | en | check | Reports |
| insights | /autopilot | employee | en | OK | HR agents |
| insights | /genai-usage | employee | en | OK | AI Intelligence usage |
| insights | /reports | employee | en | check | Reports |
| admin | /setup | admin | en | OK | Set up your company |
| admin | /settings | admin | en | OK | Settings |
| admin | /developers | admin | en | OK | Developers |
| admin | /settings/company/profile | admin | en | OK | Company |
| admin | /settings/company/branding | admin | en | OK | Company |
| admin | /settings/company/offices | admin | en | OK | Company |
| admin | /settings/company/languages | admin | en | OK | Company |
| admin | /settings/company/media | admin | en | OK | Company |
| admin | /settings/company/policies | admin | en | OK | Company |
| admin | /settings/company/modules | admin | en | OK | Company |
| admin | /settings/people/users | admin | en | OK | People & access |
| admin | /settings/people/two-step | admin | en | OK | People & access |
| admin | /settings/people/signin | admin | en | OK | People & access |
| admin | /settings/people/review | admin | en | OK | People & access |
| admin | /settings/hiring/stages | admin | en | OK | Hiring |
| admin | /settings/hiring/screening | admin | en | OK | Hiring |
| admin | /settings/hiring/interviews | admin | en | OK | Hiring |
| admin | /settings/hiring/availability | admin | en | OK | Hiring |
| admin | /settings/hiring/offers | admin | en | OK | Hiring |
| admin | /settings/hiring/bgv | admin | en | OK | Hiring |
| admin | /settings/hiring/documents | admin | en | OK | Hiring |
| admin | /settings/hiring/contacts | admin | en | OK | Hiring |
| admin | /settings/hiring/budgets | admin | en | OK | Hiring |
| admin | /settings/hiring/closed-jobs | admin | en | OK | Hiring |
| admin | /settings/hiring/careers | admin | en | OK | Hiring |
| admin | /settings/hiring/boards | admin | en | OK | Hiring |
| admin | /settings/onboarding/plans | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/employee-id | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/employee-rules | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/joining-form | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/documents | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/exit-checklist | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/after-exit | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/letters | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/leavers | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/fields | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/org | admin | en | OK | Onboarding & employees |
| admin | /settings/onboarding/employees | admin | en | check | Onboarding & employees |
| admin | /settings/performance/cycles | admin | en | OK |  |
| admin | /settings/performance/rules | admin | en | OK |  |
| admin | /settings/helpdesk/main | admin | en | OK |  |
| admin | /settings/helpdesk/asset-types | admin | en | OK |  |
| admin | /settings/helpdesk/exit-reasons | admin | en | OK |  |
| admin | /settings/helpdesk/rules | admin | en | OK |  |
| admin | /settings/communication/mailboxes | admin | en | OK | Communication |
| admin | /settings/communication/templates | admin | en | OK | Communication |
| admin | /settings/communication/email-design | admin | en | OK | Communication |
| admin | /settings/communication/rules | admin | en | OK | Communication |
| admin | /settings/communication/log | admin | en | OK | Communication |
| admin | /settings/communication/unsubscribed | admin | en | OK | Communication |
| admin | /settings/integrations/connections | admin | en | OK | Integrations |
| admin | /settings/integrations/test-email | admin | en | OK | Integrations |
| admin | /settings/integrations/esign | admin | en | OK | Integrations |
| admin | /settings/integrations/calendars | admin | en | OK | Integrations |
| admin | /settings/integrations/maps | admin | en | OK | Integrations |
| admin | /settings/integrations/storage | admin | en | check | Integrations |
| admin | /settings/integrations/job-boards | admin | en | OK | Integrations |
| admin | /settings/automation/approvals | admin | en | OK | Automation |
| admin | /settings/data/fields | admin | en | OK | Data & privacy |
| admin | /settings/data/lists | admin | en | OK | Data & privacy |
| admin | /settings/data/numbering | admin | en | OK | Data & privacy |
| admin | /settings/data/imports | admin | en | OK | Data & privacy |
| admin | /settings/data/samples | admin | en | OK | Data & privacy |
| admin | /settings/data/privacy | admin | en | OK | Data & privacy |
| admin | /settings/billing/usage | admin | en | OK | Billing & licence |
| admin | /settings/advanced/all | admin | en | OK | Advanced |
| admin | /settings/advanced/licence | admin | en | OK | Advanced |
| admin | /setup | recruiter | en | OK | Set up your company |
| admin | /settings | recruiter | en | OK | Settings |
| admin | /developers | recruiter | en | OK | Developers |
| admin | /setup | employee | en | OK | Set up your company |
| admin | /settings | employee | en | OK | Settings |
| admin | /developers | employee | en | OK | Developers |
| admin | /settings/people/roles | admin | en | OK | People & access |
| admin | /settings/onboarding/exit-interview | admin | en | OK | Onboarding & employees |
| admin | /settings/integrations/ai | admin | en | OK | Integrations |
| admin | /settings/data/health | admin | en | OK | Data & privacy |
| language-hi | / | recruiter | hi | check | शुभ संध्या, E2E |
| language-hi | /approvals | recruiter | hi | check | मेरी मंज़ूरियाँ |
| language-hi | /me | recruiter | hi | check | मेरी प्रोफ़ाइल |
| language-hi | /interviews/dashboard | recruiter | hi | check | इंटरव्यू |
| language-hi | /interviews/list | recruiter | hi | OK | सभी इंटरव्यू |
| language-hi | /interviews/my | recruiter | hi | OK | मेरे इंटरव्यू |
| language-hi | /interviews/availability | recruiter | hi | OK | मेरी उपलब्धता |
| language-hi | /interviews/interviewers | recruiter | hi | check | इंटरव्यूअर और पूल |
| language-hi | /jobs | recruiter | hi | check | नौकरियाँ |
| language-hi | /candidates/dashboard | recruiter | hi | check | उम्मीदवार |
| language-hi | /candidates/list | recruiter | hi | check | सभी उम्मीदवार |
| language-hi | /candidates/import | recruiter | hi | check | उम्मीदवार आयात करें |
| language-hi | /candidates/recycle-bin | recruiter | hi | OK | रीसायकल बिन |
| language-hi | /hr-inbox | recruiter | hi | OK | उम्मीदवारों के ईमेल |
| language-hi | /agencies | recruiter | hi | OK | भर्ती एजेंसियाँ |
| language-hi | /screening/dashboard | recruiter | hi | check | स्क्रीनिंग |
| language-hi | /screening/list | recruiter | hi | check | स्क्रीनिंग सूची |
| language-hi | /shortlisting/dashboard | recruiter | hi | check | शॉर्टलिस्टिंग |
| language-hi | /shortlisting/list | recruiter | hi | check | शॉर्टलिस्टिंग |
| language-hi | /employees | recruiter | hi | check | कर्मचारी |
| language-hi | /autopilot | recruiter | hi | check | HR एजेंट |
| language-hi | /genai-usage | recruiter | hi | check | AI इंटेलिजेंस उपयोग |
| language-hi | /reports | recruiter | hi | check | रिपोर्ट |
| language-hi | /setup | recruiter | hi | OK | अपनी कंपनी सेट करें |
| language-hi | /settings | recruiter | hi | OK | सेटिंग्स |
| language-hi | /developers | recruiter | hi | check | डेवलपर |
| language-hi | / | interviewer | hi | OK | शुभ संध्या, E2E |
| language-hi | /approvals | interviewer | hi | OK | मेरी मंज़ूरियाँ |
| language-hi | /interviews/my | interviewer | hi | OK | मेरे इंटरव्यू |
| language-hi | /interviews/availability | interviewer | hi | OK | मेरी उपलब्धता |
| language-hi | / | employee | hi | check | शुभ संध्या, sandbox.admin@example.com |
| language-hi | /approvals | employee | hi | check | मेरी मंज़ूरियाँ |
| language-hi | /me | employee | hi | check | मेरी प्रोफ़ाइल |
| language-hi | /interviews/dashboard | employee | hi | check | इंटरव्यू |
| language-hi | /interviews/list | employee | hi | OK | सभी इंटरव्यू |
| language-hi | /interviews/my | employee | hi | OK | मेरे इंटरव्यू |
| language-hi | /interviews/availability | employee | hi | OK | मेरी उपलब्धता |
| language-hi | /interviews/interviewers | employee | hi | check | इंटरव्यूअर और पूल |
| language-hi | /jobs | employee | hi | check | नौकरियाँ |
| language-hi | /candidates/dashboard | employee | hi | check | उम्मीदवार |
| language-hi | /candidates/list | employee | hi | check | सभी उम्मीदवार |
| language-hi | /candidates/import | employee | hi | check | उम्मीदवार आयात करें |
| language-hi | /candidates/recycle-bin | employee | hi | OK | रीसायकल बिन |
| language-hi | /hr-inbox | employee | hi | OK | उम्मीदवारों के ईमेल |
| language-hi | /agencies | employee | hi | OK | भर्ती एजेंसियाँ |
| language-hi | /screening/dashboard | employee | hi | check | स्क्रीनिंग |
| language-hi | /screening/list | employee | hi | check | स्क्रीनिंग सूची |
| language-hi | /shortlisting/dashboard | employee | hi | check | शॉर्टलिस्टिंग |
| language-hi | /shortlisting/list | employee | hi | check | शॉर्टलिस्टिंग |
| language-hi | /employees | employee | hi | check | कर्मचारी |
| language-hi | /autopilot | employee | hi | check | HR एजेंट |
| language-hi | /genai-usage | employee | hi | check | AI इंटेलिजेंस उपयोग |
| language-hi | /reports | employee | hi | check | रिपोर्ट |
| language-hi | /setup | employee | hi | OK | अपनी कंपनी सेट करें |
| language-hi | /settings | employee | hi | OK | सेटिंग्स |
| language-hi | /developers | employee | hi | check | डेवलपर |
| language-hi | /login | signed_out | hi | OK | साइन इन करें |
| language-hi | /forgot-password | signed_out | hi | check | अपना पासवर्ड रीसेट करें |
| language-hi | /careers | signed_out | hi | check | Sandbox के साथ काम करें |
| language-ta | / | recruiter | ta | check | மாலை வணக்கம், E2E |
| language-ta | /approvals | recruiter | ta | check | எனது ஒப்புதல்கள் |
| language-ta | /me | recruiter | ta | check | என் சுயவிவரம் |
| language-ta | /interviews/dashboard | recruiter | ta | check | நேர்காணல்கள் |
| language-ta | /interviews/list | recruiter | ta | OK | எல்லா நேர்காணல்களும் |
| language-ta | /interviews/my | recruiter | ta | OK | என் நேர்காணல்கள் |
| language-ta | /interviews/availability | recruiter | ta | OK | என் கிடைப்புத்தன்மை |
| language-ta | /interviews/interviewers | recruiter | ta | check | நேர்காணலாளர்கள் & குழுக்கள் |
| language-ta | /jobs | recruiter | ta | check | வேலைகள் |
| language-ta | /candidates/dashboard | recruiter | ta | check | விண்ணப்பதாரர்கள் |
| language-ta | /candidates/list | recruiter | ta | check | அனைத்து விண்ணப்பதாரர்கள் |
| language-ta | /candidates/import | recruiter | ta | check | விண்ணப்பதாரர்களை இறக்குமதி செய் |
| language-ta | /candidates/recycle-bin | recruiter | ta | OK | மறுசுழற்சி தொட்டி |
| language-ta | /hr-inbox | recruiter | ta | OK | விண்ணப்பதாரர் மின்னஞ்சல்கள் |
| language-ta | /agencies | recruiter | ta | OK | ஆட்சேர்ப்பு நிறுவனங்கள் |
| language-ta | /screening/dashboard | recruiter | ta | check | தேர்வாய்வு |
| language-ta | /screening/list | recruiter | ta | check | தேர்வாய்வுப் பட்டியல் |
| language-ta | /shortlisting/dashboard | recruiter | ta | check | குறும்பட்டியல் |
| language-ta | /shortlisting/list | recruiter | ta | check | தேர்வுப் பட்டியல் |
| language-ta | /employees | recruiter | ta | check | பணியாளர்கள் |
| language-ta | /autopilot | recruiter | ta | check | HR முகவர்கள் |
| language-ta | /genai-usage | recruiter | ta | check | AI இன்டெலிஜென்ஸ் பயன்பாடு |
| language-ta | /reports | recruiter | ta | check | அறிக்கைகள் |
| language-ta | /setup | recruiter | ta | OK | உங்கள் நிறுவனத்தை அமையுங்கள் |
| language-ta | /settings | recruiter | ta | OK | அமைப்புகள் |
| language-ta | /developers | recruiter | ta | check | டெவலப்பர்கள் |
| language-ta | / | interviewer | ta | OK | மாலை வணக்கம், E2E |
| language-ta | /approvals | interviewer | ta | OK | எனது ஒப்புதல்கள் |
| language-ta | /interviews/my | interviewer | ta | OK | என் நேர்காணல்கள் |
| language-ta | /interviews/availability | interviewer | ta | OK | என் கிடைப்புத்தன்மை |
| language-ta | / | employee | ta | check | மாலை வணக்கம், sandbox.admin@example.com |
| language-ta | /approvals | employee | ta | check | எனது ஒப்புதல்கள் |
| language-ta | /me | employee | ta | check | என் சுயவிவரம் |
| language-ta | /interviews/dashboard | employee | ta | check | நேர்காணல்கள் |
| language-ta | /interviews/list | employee | ta | OK | எல்லா நேர்காணல்களும் |
| language-ta | /interviews/my | employee | ta | OK | என் நேர்காணல்கள் |
| language-ta | /interviews/availability | employee | ta | OK | என் கிடைப்புத்தன்மை |
| language-ta | /interviews/interviewers | employee | ta | check | நேர்காணலாளர்கள் & குழுக்கள் |
| language-ta | /jobs | employee | ta | check | வேலைகள் |
| language-ta | /candidates/dashboard | employee | ta | check | விண்ணப்பதாரர்கள் |
| language-ta | /candidates/list | employee | ta | check | அனைத்து விண்ணப்பதாரர்கள் |
| language-ta | /candidates/import | employee | ta | check | விண்ணப்பதாரர்களை இறக்குமதி செய் |
| language-ta | /candidates/recycle-bin | employee | ta | OK | மறுசுழற்சி தொட்டி |
| language-ta | /hr-inbox | employee | ta | OK | விண்ணப்பதாரர் மின்னஞ்சல்கள் |
| language-ta | /agencies | employee | ta | OK | ஆட்சேர்ப்பு நிறுவனங்கள் |
| language-ta | /screening/dashboard | employee | ta | check | தேர்வாய்வு |
| language-ta | /screening/list | employee | ta | check | தேர்வாய்வுப் பட்டியல் |
| language-ta | /shortlisting/dashboard | employee | ta | check | குறும்பட்டியல் |
| language-ta | /shortlisting/list | employee | ta | check | தேர்வுப் பட்டியல் |
| language-ta | /employees | employee | ta | check | பணியாளர்கள் |
| language-ta | /autopilot | employee | ta | check | HR முகவர்கள் |
| language-ta | /genai-usage | employee | ta | check | AI இன்டெலிஜென்ஸ் பயன்பாடு |
| language-ta | /reports | employee | ta | check | அறிக்கைகள் |
| language-ta | /setup | employee | ta | OK | உங்கள் நிறுவனத்தை அமையுங்கள் |
| language-ta | /settings | employee | ta | OK | அமைப்புகள் |
| language-ta | /developers | employee | ta | check | டெவலப்பர்கள் |
| language-ta | /login | signed_out | ta | OK | உள்நுழை |
| language-ta | /forgot-password | signed_out | ta | check | உங்கள் கடவுச்சொல்லை மீட்டமைக்கவும் |
| language-ta | /careers | signed_out | ta | check | Sandbox உடன் பணியாற்றுங்கள் |
| today | /me | admin | en | OK | My profile |
| today | /interviews/my | admin | en | OK | My interviews |
| today | /me | recruiter | en | OK | My profile |
| today | /interviews/my | recruiter | en | OK | My interviews |
| today | /interviews/my | hiring_manager | en | OK | My interviews |
| today | /interviews/my | interviewer | en | OK | My interviews |
| today | /me | employee | en | OK | My profile |
| today | /interviews/my | employee | en | OK | My interviews |
| hiring | /candidates/recycle-bin | admin | en | OK | Recycle bin |
| hiring | /candidates/recycle-bin | recruiter | en | OK | Recycle bin |
| hiring | /candidates/recycle-bin | employee | en | OK | Recycle bin |
| admin | /settings/data/audit | admin | en | OK | Data & privacy |
| hiring | /screening/dashboard | admin | en | OK | Screening |
| hiring | /screening/dashboard | recruiter | en | OK | Screening |
| hiring | /screening/dashboard | hiring_manager | en | OK | Screening |
| hiring | /screening/dashboard | employee | en | OK | Screening |
| menu | / | hiring_manager | en | OK | Good evening, E2E |
| menu | /approvals | hiring_manager | en | OK | My approvals |
| menu | /autopilot | hiring_manager | en | OK | HR agents |
| menu | /jobs | hiring_manager | en | OK | Jobs |
| menu | /candidates/dashboard | hiring_manager | en | OK | Candidates |
| menu | /candidates/list | hiring_manager | en | OK | All candidates |
| menu | /candidates/import | hiring_manager | en | OK | Import candidates |
| menu | /hr-inbox | hiring_manager | en | OK | Candidate emails |
| menu | /agencies | hiring_manager | en | OK | Recruitment agencies |
| menu | /screening/dashboard | hiring_manager | en | OK | Screening |
| menu | /screening/list | hiring_manager | en | OK | Screening list |
| menu | /shortlisting/dashboard | hiring_manager | en | OK | Shortlisting |
| menu | /shortlisting/list | hiring_manager | en | OK | Shortlisting |
| menu | /interviews/dashboard | hiring_manager | en | OK | Interviews |
| menu | /interviews/list | hiring_manager | en | OK | All interviews |
| menu | /interviews/my | hiring_manager | en | OK | My interviews |
| menu | /interviews/availability | hiring_manager | en | OK | My availability |
| menu | /interviews/interviewers | hiring_manager | en | OK | Interviewers & pools |
| menu | /reports | hiring_manager | en | check | Reports |
| language-hi | / | hiring_manager | hi | OK | शुभ संध्या, E2E |
| language-hi | /approvals | hiring_manager | hi | OK | मेरी मंज़ूरियाँ |
| language-hi | /interviews/dashboard | hiring_manager | hi | check | इंटरव्यू |
| language-hi | /interviews/list | hiring_manager | hi | OK | सभी इंटरव्यू |
| language-hi | /interviews/my | hiring_manager | hi | OK | मेरे इंटरव्यू |
| language-hi | /interviews/availability | hiring_manager | hi | OK | मेरी उपलब्धता |
| language-hi | /interviews/interviewers | hiring_manager | hi | check | इंटरव्यूअर और पूल |
| language-hi | /jobs | hiring_manager | hi | check | नौकरियाँ |
| language-hi | /candidates/dashboard | hiring_manager | hi | check | उम्मीदवार |
| language-hi | /candidates/list | hiring_manager | hi | check | सभी उम्मीदवार |
| language-hi | /candidates/import | hiring_manager | hi | check | उम्मीदवार आयात करें |
| language-hi | /hr-inbox | hiring_manager | hi | OK | उम्मीदवारों के ईमेल |
| language-hi | /agencies | hiring_manager | hi | OK | भर्ती एजेंसियाँ |
| language-hi | /screening/dashboard | hiring_manager | hi | check | स्क्रीनिंग |
| language-hi | /screening/list | hiring_manager | hi | check | स्क्रीनिंग सूची |
| language-hi | /shortlisting/dashboard | hiring_manager | hi | check | शॉर्टलिस्टिंग |
| language-hi | /shortlisting/list | hiring_manager | hi | check | शॉर्टलिस्टिंग |
| language-hi | /autopilot | hiring_manager | hi | check | HR एजेंट |
| language-hi | /reports | hiring_manager | hi | check | रिपोर्ट |
| language-ta | / | hiring_manager | ta | OK | மாலை வணக்கம், E2E |
| language-ta | /approvals | hiring_manager | ta | OK | எனது ஒப்புதல்கள் |
| language-ta | /interviews/dashboard | hiring_manager | ta | check | நேர்காணல்கள் |
| language-ta | /interviews/list | hiring_manager | ta | OK | எல்லா நேர்காணல்களும் |
| language-ta | /interviews/my | hiring_manager | ta | OK | என் நேர்காணல்கள் |
| language-ta | /interviews/availability | hiring_manager | ta | OK | என் கிடைப்புத்தன்மை |
| language-ta | /interviews/interviewers | hiring_manager | ta | check | நேர்காணலாளர்கள் & குழுக்கள் |
| language-ta | /jobs | hiring_manager | ta | check | வேலைகள் |
| language-ta | /candidates/dashboard | hiring_manager | ta | check | விண்ணப்பதாரர்கள் |
| language-ta | /candidates/list | hiring_manager | ta | check | அனைத்து விண்ணப்பதாரர்கள் |
| language-ta | /candidates/import | hiring_manager | ta | check | விண்ணப்பதாரர்களை இறக்குமதி செய் |
| language-ta | /hr-inbox | hiring_manager | ta | OK | விண்ணப்பதாரர் மின்னஞ்சல்கள் |
| language-ta | /agencies | hiring_manager | ta | OK | ஆட்சேர்ப்பு நிறுவனங்கள் |
| language-ta | /screening/dashboard | hiring_manager | ta | check | தேர்வாய்வு |
| language-ta | /screening/list | hiring_manager | ta | check | தேர்வாய்வுப் பட்டியல் |
| language-ta | /shortlisting/dashboard | hiring_manager | ta | check | குறும்பட்டியல் |
| language-ta | /shortlisting/list | hiring_manager | ta | check | தேர்வுப் பட்டியல் |
| language-ta | /autopilot | hiring_manager | ta | check | HR முகவர்கள் |
| language-ta | /reports | hiring_manager | ta | check | அறிக்கைகள் |
| language-hi | / | admin | hi | check | शुभ संध्या, sandbox.admin@example.com |
| language-hi | /approvals | admin | hi | check | मेरी मंज़ूरियाँ |
| language-hi | /me | admin | hi | check | मेरी प्रोफ़ाइल |
| language-hi | /interviews/dashboard | admin | hi | check | इंटरव्यू |
| language-hi | /interviews/list | admin | hi | OK | सभी इंटरव्यू |
| language-hi | /interviews/my | admin | hi | OK | मेरे इंटरव्यू |
| language-hi | /interviews/availability | admin | hi | OK | मेरी उपलब्धता |
| language-hi | /interviews/interviewers | admin | hi | check | इंटरव्यूअर और पूल |
| language-hi | /jobs | admin | hi | check | नौकरियाँ |
| language-hi | /candidates/dashboard | admin | hi | check | उम्मीदवार |
| language-hi | /candidates/list | admin | hi | check | सभी उम्मीदवार |
| language-hi | /candidates/import | admin | hi | check | उम्मीदवार आयात करें |
| language-hi | /candidates/recycle-bin | admin | hi | OK | रीसायकल बिन |
| language-hi | /hr-inbox | admin | hi | OK | उम्मीदवारों के ईमेल |
| language-hi | /agencies | admin | hi | OK | भर्ती एजेंसियाँ |
| language-hi | /screening/dashboard | admin | hi | check | स्क्रीनिंग |
| language-hi | /screening/list | admin | hi | check | स्क्रीनिंग सूची |
| language-hi | /shortlisting/dashboard | admin | hi | check | शॉर्टलिस्टिंग |
| language-hi | /shortlisting/list | admin | hi | check | शॉर्टलिस्टिंग |
| language-hi | /employees | admin | hi | check | कर्मचारी |
| language-hi | /autopilot | admin | hi | check | HR एजेंट |
| language-hi | /genai-usage | admin | hi | check | AI इंटेलिजेंस उपयोग |
| language-hi | /reports | admin | hi | check | रिपोर्ट |
| language-hi | /setup | admin | hi | OK | अपनी कंपनी सेट करें |
| language-hi | /settings | admin | hi | OK | सेटिंग्स |
| language-hi | /developers | admin | hi | check | डेवलपर |
| language-hi | /settings/company/profile | admin | hi | check | कंपनी |
| language-hi | /settings/company/branding | admin | hi | check | कंपनी |
| language-hi | /settings/company/offices | admin | hi | check | कंपनी |
| language-hi | /settings/company/languages | admin | hi | check | कंपनी |
| language-hi | /settings/company/media | admin | hi | OK | कंपनी |
| language-hi | /settings/company/policies | admin | hi | check | कंपनी |
| language-hi | /settings/company/modules | admin | hi | check | कंपनी |
| language-hi | /settings/people/users | admin | hi | check | लोग और पहुँच |
| language-hi | /settings/people/roles | admin | hi | check | लोग और पहुँच |
| language-hi | /settings/people/two-step | admin | hi | check | लोग और पहुँच |
| language-hi | /settings/people/signin | admin | hi | check | लोग और पहुँच |
| language-hi | /settings/people/review | admin | hi | check | लोग और पहुँच |
| language-hi | /settings/hiring/stages | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/scoring | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/screening | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/interviews | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/availability | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/offers | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/bgv | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/documents | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/contacts | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/budgets | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/closed-jobs | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/careers | admin | hi | check | भर्ती |
| language-hi | /settings/hiring/boards | admin | hi | OK | भर्ती |
| language-hi | /settings/onboarding/plans | admin | hi | check | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/employee-id | admin | hi | OK | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/employee-rules | admin | hi | check | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/joining-form | admin | hi | check | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/documents | admin | hi | check | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/exit-interview | admin | hi | OK | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/exit-checklist | admin | hi | OK | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/after-exit | admin | hi | OK | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/letters | admin | hi | OK | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/leavers | admin | hi | check | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/fields | admin | hi | check | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/org | admin | hi | check | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/onboarding/employees | admin | hi | check | ऑनबोर्डिंग और कर्मचारी |
| language-hi | /settings/performance/cycles | admin | hi | OK |  |
| language-hi | /settings/performance/rules | admin | hi | OK |  |
| language-hi | /settings/helpdesk/main | admin | hi | OK |  |
| language-hi | /settings/helpdesk/asset-types | admin | hi | OK |  |
| language-hi | /settings/helpdesk/exit-reasons | admin | hi | OK |  |
| language-hi | /settings/helpdesk/rules | admin | hi | OK |  |
| language-hi | /settings/communication/mailboxes | admin | hi | check | संचार |
| language-hi | /settings/communication/templates | admin | hi | check | संचार |
| language-hi | /settings/communication/email-design | admin | hi | check | संचार |
| language-hi | /settings/communication/rules | admin | hi | OK | संचार |
| language-hi | /settings/communication/log | admin | hi | check | संचार |
| language-hi | /settings/communication/unsubscribed | admin | hi | check | संचार |
| language-hi | /settings/integrations/connections | admin | hi | check | इंटीग्रेशन |
| language-hi | /settings/integrations/test-email | admin | hi | check | इंटीग्रेशन |
| language-hi | /settings/integrations/ai | admin | hi | check | इंटीग्रेशन |
| language-hi | /settings/integrations/esign | admin | hi | OK | इंटीग्रेशन |
| language-hi | /settings/integrations/calendars | admin | hi | check | इंटीग्रेशन |
| language-hi | /settings/integrations/maps | admin | hi | check | इंटीग्रेशन |
| language-hi | /settings/integrations/storage | admin | hi | check | इंटीग्रेशन |
| language-hi | /settings/integrations/job-boards | admin | hi | check | इंटीग्रेशन |
| language-hi | /settings/automation/approvals | admin | hi | check | ऑटोमेशन |
| language-hi | /settings/data/fields | admin | hi | check | डेटा और गोपनीयता |
| language-hi | /settings/data/lists | admin | hi | check | डेटा और गोपनीयता |
| language-hi | /settings/data/numbering | admin | hi | check | डेटा और गोपनीयता |
| language-hi | /settings/data/imports | admin | hi | check | डेटा और गोपनीयता |
| language-hi | /settings/data/samples | admin | hi | check | डेटा और गोपनीयता |
| language-hi | /settings/data/privacy | admin | hi | check | डेटा और गोपनीयता |
| language-hi | /settings/data/audit | admin | hi | check | डेटा और गोपनीयता |
| language-hi | /settings/data/health | admin | hi | check | डेटा और गोपनीयता |
| language-hi | /settings/billing/usage | admin | hi | OK | बिलिंग और लाइसेंस |
| language-hi | /settings/advanced/all | admin | hi | check | एडवांस्ड |
| language-hi | /settings/advanced/licence | admin | hi | check | एडवांस्ड |
| language-ta | / | admin | ta | check | மாலை வணக்கம், sandbox.admin@example.com |
| language-ta | /approvals | admin | ta | check | எனது ஒப்புதல்கள் |
| language-ta | /me | admin | ta | check | என் சுயவிவரம் |
| language-ta | /interviews/dashboard | admin | ta | check | நேர்காணல்கள் |
| language-ta | /interviews/list | admin | ta | OK | எல்லா நேர்காணல்களும் |
| language-ta | /interviews/my | admin | ta | OK | என் நேர்காணல்கள் |
| language-ta | /interviews/availability | admin | ta | OK | என் கிடைப்புத்தன்மை |
| language-ta | /interviews/interviewers | admin | ta | check | நேர்காணலாளர்கள் & குழுக்கள் |
| language-ta | /jobs | admin | ta | check | வேலைகள் |
| language-ta | /candidates/dashboard | admin | ta | check | விண்ணப்பதாரர்கள் |
| language-ta | /candidates/list | admin | ta | check | அனைத்து விண்ணப்பதாரர்கள் |
| language-ta | /candidates/import | admin | ta | check | விண்ணப்பதாரர்களை இறக்குமதி செய் |
| language-ta | /candidates/recycle-bin | admin | ta | OK | மறுசுழற்சி தொட்டி |
| language-ta | /hr-inbox | admin | ta | OK | விண்ணப்பதாரர் மின்னஞ்சல்கள் |
| language-ta | /agencies | admin | ta | OK | ஆட்சேர்ப்பு நிறுவனங்கள் |
| language-ta | /screening/dashboard | admin | ta | check | தேர்வாய்வு |
| language-ta | /screening/list | admin | ta | check | தேர்வாய்வுப் பட்டியல் |
| language-ta | /shortlisting/dashboard | admin | ta | check | குறும்பட்டியல் |
| language-ta | /shortlisting/list | admin | ta | check | தேர்வுப் பட்டியல் |
| language-ta | /employees | admin | ta | check | பணியாளர்கள் |
| language-ta | /autopilot | admin | ta | check | HR முகவர்கள் |
| language-ta | /genai-usage | admin | ta | check | AI இன்டெலிஜென்ஸ் பயன்பாடு |
| language-ta | /reports | admin | ta | check | அறிக்கைகள் |
| language-ta | /setup | admin | ta | OK | உங்கள் நிறுவனத்தை அமையுங்கள் |
| language-ta | /settings | admin | ta | OK | அமைப்புகள் |
| language-ta | /developers | admin | ta | check | டெவலப்பர்கள் |
| language-ta | /settings/company/profile | admin | ta | check | நிறுவனம் |
| language-ta | /settings/company/branding | admin | ta | check | நிறுவனம் |
| language-ta | /settings/company/offices | admin | ta | check | நிறுவனம் |
| language-ta | /settings/company/languages | admin | ta | check | நிறுவனம் |
| language-ta | /settings/company/media | admin | ta | OK | நிறுவனம் |
| language-ta | /settings/company/policies | admin | ta | check | நிறுவனம் |
| language-ta | /settings/company/modules | admin | ta | check | நிறுவனம் |
| language-ta | /settings/people/users | admin | ta | check | நபர்கள் & அணுகல் |
| language-ta | /settings/people/roles | admin | ta | check | நபர்கள் & அணுகல் |
| language-ta | /settings/people/two-step | admin | ta | check | நபர்கள் & அணுகல் |
| language-ta | /settings/people/signin | admin | ta | check | நபர்கள் & அணுகல் |
| language-ta | /settings/people/review | admin | ta | check | நபர்கள் & அணுகல் |
| language-ta | /settings/hiring/stages | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/scoring | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/screening | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/interviews | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/availability | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/offers | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/bgv | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/documents | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/contacts | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/budgets | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/closed-jobs | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/careers | admin | ta | check | பணியமர்த்தல் |
| language-ta | /settings/hiring/boards | admin | ta | OK | பணியமர்த்தல் |
| language-ta | /settings/onboarding/plans | admin | ta | check | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/employee-id | admin | ta | OK | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/employee-rules | admin | ta | check | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/joining-form | admin | ta | check | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/documents | admin | ta | check | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/exit-interview | admin | ta | OK | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/exit-checklist | admin | ta | OK | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/after-exit | admin | ta | OK | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/letters | admin | ta | OK | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/leavers | admin | ta | check | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/fields | admin | ta | check | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/org | admin | ta | check | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/onboarding/employees | admin | ta | check | சேர்க்கை & பணியாளர்கள் |
| language-ta | /settings/performance/cycles | admin | ta | OK |  |
| language-ta | /settings/performance/rules | admin | ta | OK |  |
| language-ta | /settings/helpdesk/main | admin | ta | OK |  |
| language-ta | /settings/helpdesk/asset-types | admin | ta | OK |  |
| language-ta | /settings/helpdesk/exit-reasons | admin | ta | OK |  |
| language-ta | /settings/helpdesk/rules | admin | ta | OK |  |
| language-ta | /settings/communication/mailboxes | admin | ta | check | தகவல்தொடர்பு |
| language-ta | /settings/communication/templates | admin | ta | check | தகவல்தொடர்பு |
| language-ta | /settings/communication/email-design | admin | ta | check | தகவல்தொடர்பு |
| language-ta | /settings/communication/rules | admin | ta | OK | தகவல்தொடர்பு |
| language-ta | /settings/communication/log | admin | ta | check | தகவல்தொடர்பு |
| language-ta | /settings/communication/unsubscribed | admin | ta | check | தகவல்தொடர்பு |
| language-ta | /settings/integrations/connections | admin | ta | check | ஒருங்கிணைப்புகள் |
| language-ta | /settings/integrations/test-email | admin | ta | check | ஒருங்கிணைப்புகள் |
| language-ta | /settings/integrations/ai | admin | ta | check | ஒருங்கிணைப்புகள் |
| language-ta | /settings/integrations/esign | admin | ta | OK | ஒருங்கிணைப்புகள் |
| language-ta | /settings/integrations/calendars | admin | ta | check | ஒருங்கிணைப்புகள் |
| language-ta | /settings/integrations/maps | admin | ta | check | ஒருங்கிணைப்புகள் |
| language-ta | /settings/integrations/storage | admin | ta | check | ஒருங்கிணைப்புகள் |
| language-ta | /settings/integrations/job-boards | admin | ta | check | ஒருங்கிணைப்புகள் |
| language-ta | /settings/automation/approvals | admin | ta | check | தானியக்கம் |
| language-ta | /settings/data/fields | admin | ta | check | தரவு & தனியுரிமை |
| language-ta | /settings/data/lists | admin | ta | check | தரவு & தனியுரிமை |
| language-ta | /settings/data/numbering | admin | ta | check | தரவு & தனியுரிமை |
| language-ta | /settings/data/imports | admin | ta | check | தரவு & தனியுரிமை |
| language-ta | /settings/data/samples | admin | ta | check | தரவு & தனியுரிமை |
| language-ta | /settings/data/privacy | admin | ta | check | தரவு & தனியுரிமை |
| language-ta | /settings/data/audit | admin | ta | check | தரவு & தனியுரிமை |
| language-ta | /settings/data/health | admin | ta | check | தரவு & தனியுரிமை |
| language-ta | /settings/billing/usage | admin | ta | OK | கட்டணம் & உரிமம் |
| language-ta | /settings/advanced/all | admin | ta | check | மேம்பட்டது |
| language-ta | /settings/advanced/licence | admin | ta | check | மேம்பட்டது |
