# Part 36 proof: Claude (claude-opus-5-5) with the HR Automation MCP server

Server `http://127.0.0.1:8010/mcp` (sandbox company `ctd-techs-sandbox`), key "MCP proof (Part 36)" (no 'sensitive' scope).

Tools offered to Claude: search_candidates, get_application, get_journey, list_jobs, get_job, list_waiting_cards, hiring_funnel_summary, who_joins, policy_answer, screen_resume, draft_jd, create_job, add_application, send_interview_times, decide_card


## Question

> Who is waiting for an interview decision?


- tool call `list_waiting_cards` {}
  - result: `{
  "summary": "3 card(s) waiting for you.",
  "items": [
    {
      "id": "0b8be803-7b68-41de-b8af-2bd2de53f600",
      "agent": "onboarding",
      "kind": "interviewer_link",
      "title": "Link interviewer Sandbox Interviewer (i***@example.com) to an employee, or add them as one",
      "entity_type": "interviewer_availability",
      "entity_id": "226ba266-ee91-4c2c-b828-249a79900b65",
      "created_at": "2026-11-20T22:25:19.732275+05:30"
    },
    {
      "id": "5db03f2b-0cdf-4c83-b7f3-c70934c80b82",
      "agent": "onboarding",
      "kind": "interviewer_link",
      "title": "Link `

- tool call `search_candidates` {"status": "interviewed", "limit": 50}
  - result: `{
  "summary": "No candidate matches.",
  "total": 0,
  "items": []
}`

- tool call `search_candidates` {"limit": 100}
  - result: `{
  "summary": "1 matching application(s); showing 1.",
  "total": 1,
  "items": [
    {
      "application_id": "abf3cb03-cc33-4af8-9ac9-90522ee776ca",
      "candidate_id": "20294224-67bb-408f-a443-cca474f4d70c",
      "name": "Kiran Das",
      "email": "k***@example.com",
      "job_id": "f494e13c-e9db-4bd2-a90c-569d6629b0ce",
      "job": "Sandbox Backend Developer",
      "status": "hr_selected",
      "match_score": 95.0,
      "applied_on": "2026-11-20T22:29:09.769143+05:30"
    }
  ]
}`

- tool call `get_application` {"application_id": "abf3cb03-cc33-4af8-9ac9-90522ee776ca"}
  - result: `{
  "summary": "Status: hr selected. Next step: Interview times are being arranged. Score 98.",
  "id": "abf3cb03-cc33-4af8-9ac9-90522ee776ca",
  "job_id": "f494e13c-e9db-4bd2-a90c-569d6629b0ce",
  "candidate_id": "20294224-67bb-408f-a443-cca474f4d70c",
  "status": "hr_selected",
  "score": 98,
  "missing_skills": [],
  "next_step": "Interview times are being arranged",
  "waiting_card": null,
  "created_at": "2026-11-20T22:29:09.769143+05:30"
}`

**Claude's answer:**

No one is waiting for an interview decision right now.

- **Interview decision cards:** None. You have 3 cards waiting, but none of them is about an interview decision. All 3 ask you to link an interviewer to an employee record, or add them as an employee:
  - Sandbox Interviewer (card `0b8be803-7b68-41de-b8af-2bd2de53f600`)
  - E2E Interviewer (card `5db03f2b-0cdf-4c83-b7f3-c70934c80b82`)
  - E2E Hiring Manager (card `112e37f1-70d7-41cf-b103-57218c72ab3f`)
- **Interviewed candidates:** None have the status "interviewed".
- **Closest case:** Kiran Das (application `abf3cb03-cc33-4af8-9ac9-90522ee776ca`) for Sandbox Backend Developer (job `f494e13c-e9db-4bd2-a90c-569d6629b0ce`). HR has selected Kiran (status "hr selected"), but the interview hasn't happened yet. The next step is "Interview times are being arranged", and there's no card waiting on this application. The score shows as 98 on the application but 95 in the search list.

Kiran is the only application in the system. If you want to speed things up, I can send Kiran interview times now. Kiran would get an email.


## Question

> Screen this resume for job Sandbox Backend Developer.
> 
> Priya Test Candidate - Backend Developer (made-up resume for a test)
> 5 years building REST APIs in Python (FastAPI, Django) and PostgreSQL; Docker, AWS (ECS, RDS), Redis, Celery.
> Led the move of a payments service to async FastAPI; wrote pytest suites with 90% coverage; CI with GitHub Actions.
> B.Tech Computer Science, 2019. Chennai.


- tool call `list_jobs` {}
  - result: `{
  "summary": "2 job(s).",
  "items": [
    {
      "id": "f494e13c-e9db-4bd2-a90c-569d6629b0ce",
      "title": "Sandbox Backend Developer",
      "status": "published",
      "department": "Engineering",
      "location": "Chennai",
      "positions_count": 1,
      "has_jd": true,
      "published_platforms": {
        "naukri": false,
        "linkedin": false,
        "career_portal": true
      },
      "created_at": "2026-11-20T22:18:18.805398+05:30"
    },
    {
      "id": "e7c81ccd-efb0-4124-a937-5b4ac750209e",
      "title": "Sandbox Python Developer",
      "status": "draft",
    `

- tool call `screen_resume` {"job_id": "f494e13c-e9db-4bd2-a90c-569d6629b0ce", "resume_text": "<334 characters>"}
  - result: `{
  "summary": "Score 88/100. Strong fit",
  "score": 88,
  "location_score": 100,
  "reasons": [
    "Strong fit",
    "Skills match 100%"
  ],
  "missing_skills": [],
  "knockouts": []
}`

**Claude's answer:**

Priya Test Candidate scored **88/100** for Sandbox Backend Developer, which the screening rates a **strong fit**.

- **Skills:** matches 100% of the required skills, with none missing.
- **Location:** 100, since she's in Chennai and so is the job.
- **Knock-out questions:** none failed.

This was only a test screening, so nothing was saved and no application was created. If you want her in the pipeline, I can add an application, but I'll need her resume file, her email and her consent.

Job id used: `f494e13c-e9db-4bd2-a90c-569d6629b0ce`

