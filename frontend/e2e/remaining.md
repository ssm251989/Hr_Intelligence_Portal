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
