"""Part 36: the MCP server - a company's own AI assistant (Claude, ChatGPT, Copilot ...) asks HR Automation questions
and starts work through the Model Context Protocol.

Every tool calls the SAME function the public API (app.public_api.router) or the screen uses - nothing is
re-implemented, so the same rules, approval cards and permissions apply. A screen route called directly skips its
FastAPI permission dependency, so those tools check the permission themselves (need_permission) first.

Safety (36.4): no tool deletes anything; a decision about a person happens only through decide_card with
confirm=true (without it the tool says what would happen and changes nothing); creating a job never publishes it;
every call is written to the audit log with the key's name (app.mcp.context.tool_call). Personal data is masked
unless the key has the "sensitive" scope (app.mcp.masking).
"""

import base64
import binascii
import io
from datetime import date
from typing import Any, Literal, Optional
from uuid import UUID

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.prompts.base import UserMessage
from mcp_types import ToolAnnotations

from app.mcp.context import tool_call
from app.mcp.masking import mask
from app.public_api.base import need_permission

INSTRUCTIONS = (
    "HR Automation for one company. Read tools look up candidates, applications, jobs, approval cards, the hiring "
    "funnel, joiners and the HR handbook. Act tools screen a resume, draft a JD, create a job (never published), add an "
    "application, send interview times and decide an approval card. Everything acts as the person who created the API "
    "key, with their permissions. Decisions about a person are approval cards: call decide_card without confirm first, "
    "show the person what will happen, and only then call it again with confirm=true. Nothing can be deleted here. "
    "Personal data is masked unless the key has the 'sensitive' scope."
)

mcp = MCPServer(name="HR Automation", title="HR Automation", version="1.0.0", instructions=INSTRUCTIONS)

READ = ToolAnnotations(read_only_hint=True, destructive_hint=False, open_world_hint=False)
ACT = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False)
SENDS = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=True)


def _out(f, summary: str, **data: Any) -> dict:
    """Plain words first, then the ids and figures (encoded as the public API encodes them); masked unless the key has
    "sensitive"."""
    from fastapi.encoders import jsonable_encoder

    return mask(jsonable_encoder({"summary": summary, **data}), f.sensitive)


def _uuid(value: Optional[str], what: str) -> Optional[UUID]:
    if value in (None, ""):
        return None
    try:
        return UUID(str(value))
    except ValueError as exc:
        raise ToolError(f"invalid: {what} must be an id like 3f2b...-... (from another tool's answer).") from exc


# ======================================================================== read


@mcp.tool(annotations=READ, description=(
    "Find candidates by name or email (optionally only one job or one status). Returns each application with its "
    "id, job, status and match score. Scope: candidates."))
def search_candidates(query: str = "", job_id: Optional[str] = None, status: Optional[str] = None, limit: int = 20) -> dict:
    from app.candidates.router import list_candidate_applications

    args = {"query": query, "job_id": job_id, "status": status, "limit": limit}
    with tool_call("search_candidates", "candidates", args) as f:
        page = list_candidate_applications(page=1, page_size=max(1, min(int(limit or 20), 50)), search=(query or "").strip() or None,
                                           job_role_id=_uuid(job_id, "job_id"), status=status or None, source=None, location=None,
                                           experience_min=None, experience_max=None, applied_after=None, applied_before=None,
                                           match_score_min=None, match_score_max=None, notice_max=None, tags=None, score_field="match_score",
                                           db=f.db, current_user=f.caller.user)
        data = page.model_dump(mode="json") if hasattr(page, "model_dump") else dict(page)
        items = [{"application_id": r.get("application_id"), "candidate_id": r.get("candidate_id"), "name": r.get("candidate_name"),
                  "email": r.get("candidate_email"), "job_id": r.get("job_role_id"), "job": r.get("job_title"), "status": r.get("status"),
                  "match_score": r.get("match_score"), "applied_on": r.get("applied_on")} for r in data.get("items", [])]
        total = data.get("total", len(items))
        return _out(f, f"{total} matching application(s); showing {len(items)}." if total else "No candidate matches.", total=total, items=items)


@mcp.tool(annotations=READ, description=(
    "One application: status, score, the next step in plain words and the approval card waiting for HR (if any). "
    "Scope: candidates."))
def get_application(application_id: str) -> dict:
    from app.public_api.router import get_application as api_get

    with tool_call("get_application", "candidates", {"application_id": application_id}) as f:
        aid = _uuid(application_id, "application_id")
        f.entity_id = aid
        d = api_get(aid, f.db, f.caller)
        card = d.get("waiting_card")
        summary = f"Status: {(d.get('status') or '').replace('_', ' ')}. Next step: {d.get('next_step')}." + (
            f" Score {d['score']}." if d.get("score") is not None else "") + (f" Waiting for HR: {card['title']} (card {card['id']})." if card else "")
        return _out(f, summary, **d)


@mcp.tool(annotations=READ, description="What the HR agents did for one application, oldest first. Scope: candidates.")
def get_journey(application_id: str) -> dict:
    from app.public_api.router import journey

    with tool_call("get_journey", "candidates", {"application_id": application_id}) as f:
        aid = _uuid(application_id, "application_id")
        f.entity_id = aid
        items = journey(aid, f.db, f.caller)["items"]
        return _out(f, f"{len(items)} step(s) so far." if items else "The agents have not done anything for this application yet.", items=items)


@mcp.tool(annotations=READ, description="The company's jobs (optionally one status, e.g. open or draft). Scope: jobs.")
def list_jobs(status: Optional[str] = None) -> dict:
    from app.public_api.router import list_jobs as api_list

    with tool_call("list_jobs", "jobs", {"status": status}) as f:
        items = api_list(status or None, f.db, f.caller)["items"]
        return _out(f, f"{len(items)} job(s).", items=items)


@mcp.tool(annotations=READ, description="One job with its JD (the salary band only with the 'sensitive' scope). Scope: jobs.")
def get_job(job_id: str) -> dict:
    from app.public_api.router import get_job as api_get

    with tool_call("get_job", "jobs", {"job_id": job_id}) as f:
        jid = _uuid(job_id, "job_id")
        f.entity_id = jid
        d = api_get(jid, f.db, f.caller)
        return _out(f, f"{d['title']} - {d['status']}, {d['positions_count']} position(s)" + ("" if d.get("has_jd") else ", no JD yet") + ".", **d)


@mcp.tool(annotations=READ, description=(
    "The approval cards waiting for the key's owner (the same cards as 'Waiting for you' on the screens). "
    "Decide one with decide_card. Scope: cards."))
def list_waiting_cards() -> dict:
    from app.public_api.router import cards

    with tool_call("list_waiting_cards", "cards", {}) as f:
        items = [{k: c.get(k) for k in ("id", "agent", "kind", "title", "entity_type", "entity_id", "created_at")}
                 for c in cards("pending", f.db, f.caller)["items"]]
        return _out(f, f"{len(items)} card(s) waiting for you." if items else "Nothing is waiting for you.", items=items)


@mcp.tool(annotations=READ, description=(
    "The hiring funnel: how many applications reached each stage (applied, screened, shortlisted, interviewed, offered, "
    "joined) in a period, for all jobs or one job. Scope: candidates."))
def hiring_funnel_summary(period: Literal["7d", "30d", "90d", "year"] = "30d", job_id: Optional[str] = None) -> dict:
    from app.experience.home_router import hiring_funnel

    with tool_call("hiring_funnel_summary", "candidates", {"period": period, "job_id": job_id}) as f:
        need_permission(f.caller, f.db, "recruitment.pipeline.view")
        jid = _uuid(job_id, "job_id")
        d = hiring_funnel(period=period, job_id=str(jid) if jid else None, locale="en", db=f.db, current_user=f.caller.user)
        stages = [{"stage": s.get("key"), "count": s.get("count"), "pct_of_previous": s.get("pct_of_previous"),
                   "stopped": s.get("stopped"), "still_here": s.get("still_here")} for s in d.get("stages", [])]
        words = ", ".join(f"{s['stage']} {s['count']}" for s in stages)
        return _out(f, f"Last {period}: {words}." if stages else "No applications in this period.", period=period, job_id=job_id,
                    total=d.get("total"), stages=stages)


@mcp.tool(annotations=READ, description=(
    "Who joins between two dates (YYYY-MM-DD, both included; default the next 30 days), with role, joining date and how "
    "ready they are. Scope: onboarding."))
def who_joins(date_from: Optional[date] = None, date_to: Optional[date] = None) -> dict:
    from datetime import timedelta

    from app.experience.ui_onboarding_router import board

    with tool_call("who_joins", "onboarding", {"date_from": str(date_from or ""), "date_to": str(date_to or "")}) as f:
        need_permission(f.caller, f.db, "onboarding.preboarding.view")
        start = date_from or date.today()
        end = date_to or (start + timedelta(days=30))
        if end < start:
            raise ToolError("invalid: date_to is before date_from.")
        d = board(lang="en", db=f.db, current_user=f.caller.user)
        people = []
        for c in list(d.get("cards", [])) + list(d.get("recent_joiners", [])):
            jd = c.get("joining_date")
            if jd and start <= date.fromisoformat(str(jd)[:10]) <= end:
                people.append({"case_id": c.get("case_id"), "candidate_id": c.get("candidate_id"), "name": c.get("name"), "email": c.get("email"),
                               "role": c.get("role"), "department": c.get("department"), "joining_date": str(jd)[:10],
                               "readiness_percent": c.get("readiness_percent"), "stage": c.get("stage")})
        people.sort(key=lambda p: p["joining_date"])
        return _out(f, f"{len(people)} person(s) join between {start} and {end}." if people else f"Nobody joins between {start} and {end}.",
                    date_from=str(start), date_to=str(end), people=people)


@mcp.tool(annotations=READ, description=(
    "Answer from the company's HR handbook and policies: the passages that answer the question, each with the "
    "document and section it came from. Says so when the handbook does not cover it. Scope: policies."))
def policy_answer(question: str) -> dict:
    from app.copilot.retrieval import confidence, search
    from app.platform.iam.roles import role_names_for

    with tool_call("policy_answer", "policies", {"question": question}) as f:
        need_permission(f.caller, f.db, "copilot.chat.view")
        if len((question or "").strip()) < 3:
            raise ToolError("invalid: ask a question (at least 3 characters).")
        hits = search(f.db, f.caller.tenant, question, role_names=role_names_for(f.db, f.caller.tenant, f.caller.user), k=4)
        conf = round(confidence(hits, question), 2)
        passages = [{"document_id": h.document_id, "document": h.document_title, "section": h.heading or "", "text": h.text,
                     "resource": f"hra://policies/{h.document_id}"} for h in hits]
        if not passages or conf < 0.2:
            return _out(f, "The handbook does not answer this clearly - ask HR.", confidence=conf, passages=passages)
        first = passages[0]
        return _out(f, f"Found in '{first['document']}'" + (f", section '{first['section']}'" if first["section"] else "") + ".",
                    confidence=conf, passages=passages)


# ======================================================================== act


@mcp.tool(annotations=ACT, description=(
    "Screen a resume against a job (job_id) or a JD text: score 0-100, reasons and missing skills. Nothing is stored. "
    "Scope: screening."))
async def screen_resume(resume_text: str, job_id: Optional[str] = None, jd_text: Optional[str] = None) -> dict:
    from app.public_api.router import screen

    with tool_call("screen_resume", "screening", {"resume_text": resume_text, "job_id": job_id, "jd_text": jd_text}) as f:
        jid = _uuid(job_id, "job_id")
        f.entity_id = jid
        r = await screen(resume=None, resume_text=resume_text, jd_text=jd_text, job_id=jid, db=f.db, c=f.caller)
        d = r.model_dump()
        return _out(f, f"Score {d['score']}/100." + (f" {d['reasons'][0]}" if d["reasons"] else ""), **d)


@mcp.tool(annotations=ACT, description=(
    "Draft a job description from the role inputs (the Job agent's drafting). Nothing is saved or published. Scope: jobs."))
def draft_jd(title: str, department: Optional[str] = None, location: Optional[str] = None, key_responsibilities: Optional[str] = None,
             must_have_skills: Optional[list[str]] = None, good_to_have_skills: Optional[list[str]] = None) -> dict:
    from app.public_api.router import JdDraftIn, jd_draft

    with tool_call("draft_jd", "jobs", {"title": title, "department": department, "location": location}) as f:
        body = JdDraftIn(title=title, department=department, location=location, key_responsibilities=key_responsibilities,
                         technical_skills_must_have=must_have_skills or [], technical_skills_good_to_have=good_to_have_skills or [])
        d = jd_draft(body, f.db, f.caller)
        return _out(f, "JD drafted. Use it in create_job (jd_text) or change it first.", **d)


@mcp.tool(annotations=ACT, description=(
    "Create a job as a DRAFT. The Job agent then prepares a 'Publish' approval card for HR - this tool never publishes "
    "a job. The key's owner must be a recruiter or an admin. Scope: jobs."))
def create_job(title: str, department: Optional[str] = None, location: Optional[str] = None,
               job_type: Optional[Literal["Full-time", "Part-time", "Contract"]] = None, positions_count: int = 1,
               experience_min_years: Optional[float] = None, experience_max_years: Optional[float] = None,
               must_have_skills: Optional[list[str]] = None, good_to_have_skills: Optional[list[str]] = None,
               key_responsibilities: Optional[str] = None, jd_text: Optional[str] = None, hiring_manager_id: Optional[str] = None) -> dict:
    from app.public_api.router import JobIn, create_job as api_create

    args = {"title": title, "department": department, "location": location, "positions_count": positions_count}
    with tool_call("create_job", "jobs", args) as f:
        try:
            body = JobIn(title=title, department=department, location=location, job_type=job_type, positions_count=positions_count,
                         experience_min_years=experience_min_years, experience_max_years=experience_max_years,
                         technical_skills_must_have=must_have_skills or [], technical_skills_good_to_have=good_to_have_skills or [],
                         key_responsibilities=key_responsibilities, jd_text=jd_text, hiring_manager_id=_uuid(hiring_manager_id, "hiring_manager_id"))
        except ValueError as exc:
            raise ToolError(f"invalid: {str(exc).splitlines()[0][:300]}") from exc
        d = api_create(body, f.db, f.caller)
        f.entity_id = UUID(d["id"])
        return _out(f, f"Job '{d['title']}' created as {d['status']}. It is not published: the Job agent prepares a Publish card for HR.", **d)


@mcp.tool(annotations=ACT, description=(
    "Add an application for a candidate to a job, the same way as the careers page (duplicate check, consent, "
    "knock-out questions). The resume is a file sent as base64 (PDF, Word or an image). Needs the candidate's consent "
    "and the consent wording they agreed to. Screening then runs, so this can take a minute. Scope: candidates."))
async def add_application(job_id: str, full_name: str, email: str, resume_base64: str, resume_filename: str, consent: bool, consent_text: str,
                          phone: Optional[str] = None, knockout_answers: Optional[list[str]] = None, current_ctc: Optional[float] = None,
                          expected_ctc: Optional[float] = None, notice_period_days: Optional[int] = None) -> dict:
    import json

    from fastapi import BackgroundTasks
    from starlette.datastructures import UploadFile

    from app.public_api.router import MAX_RESUME, apply

    args = {"job_id": job_id, "full_name": full_name, "resume_filename": resume_filename, "resume_base64": resume_base64, "consent": consent,
            "consent_text": consent_text}
    with tool_call("add_application", "candidates", args) as f:
        jid = _uuid(job_id, "job_id")
        try:
            data = base64.b64decode(resume_base64, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ToolError("invalid: resume_base64 is not base64.") from exc
        if len(data) > MAX_RESUME:
            raise ToolError("invalid: the resume file is too big (5 MB at most).")
        tasks = BackgroundTasks()
        d = await apply(job_id=jid, background_tasks=tasks, resume=UploadFile(io.BytesIO(data), size=len(data), filename=resume_filename),
                        full_name=full_name, email=email, phone=phone, consent=consent, consent_text=consent_text,
                        knockout_answers=json.dumps(knockout_answers) if knockout_answers else None, current_ctc=current_ctc,
                        expected_ctc=expected_ctc, notice_period_days=notice_period_days, db=f.db, c=f.caller)
        f.entity_id = UUID(d["application_id"])
        await tasks()  # what the careers page runs after its answer (resume reading, screening)
        return _out(f, f"Application added ({d['status']}). Follow it with get_application.", **d)


@mcp.tool(annotations=SENDS, description=(
    "Send interview times to the candidate now (the same as the 'Send interview times' button). The candidate gets an "
    "email. Scope: scheduling."))
def send_interview_times(application_id: str) -> dict:
    from app.public_api.router import send_interview_times as api_send

    with tool_call("send_interview_times", "scheduling", {"application_id": application_id}) as f:
        aid = _uuid(application_id, "application_id")
        f.entity_id = aid
        d = api_send(aid, f.db, f.caller)
        return _out(f, f"Interview times: {d.get('outcome')}.", **d)


_WHAT_HAPPENS = {
    "approve": "The card is approved and what it proposes is carried out exactly as on the 'Waiting for you' screen.",
    "edit": "Your changed version (payload) is carried out instead of the card's own.",
    "reject": "The card is declined. Nothing it proposes is carried out.",
}


@mcp.tool(annotations=ACT, description=(
    "Approve, change-and-approve (edit, with payload) or decline (reject) an approval card. Only cards the key's owner "
    "may decide. Without confirm=true it changes NOTHING and says what would happen - show that to the person and ask; "
    "call again with confirm=true only after they agree. Scope: cards."))
def decide_card(card_id: str, action: Literal["approve", "edit", "reject"], confirm: bool = False, payload: Optional[dict] = None) -> dict:
    from app.agents.service import suggestion_to_dict
    from app.models.intelligence import AgentSuggestion
    from app.platform.iam.authz import has_permission
    from app.public_api.router import DecisionIn, decide_card as api_decide

    with tool_call("decide_card", "cards", {"card_id": card_id, "action": action, "confirm": confirm, "payload": payload}) as f:
        cid = _uuid(card_id, "card_id")
        f.entity_id = cid
        s = f.db.get(AgentSuggestion, cid)
        if s is None or s.tenant_id != f.caller.tenant.tenant_id:
            raise ToolError("not_found: No card with this id in your company.")
        if s.status != "pending":
            raise ToolError(f"conflict: This card is already {s.status} - nothing to decide.")
        if s.reviewer_user_id != f.caller.user.id and not has_permission(f.db, f.caller.tenant, f.caller.user, s.reviewer_permission):
            raise ToolError(f"forbidden: The key's owner may not decide this card (it needs '{s.reviewer_permission}').")
        if action == "edit" and not payload:
            raise ToolError("invalid: action=edit needs the changed card in payload.")
        card = suggestion_to_dict(s)
        if not confirm:
            return _out(f, f"Nothing changed yet. {action.capitalize()} '{s.title}'? {_WHAT_HAPPENS[action]} "
                           "Ask the person, then call decide_card again with confirm=true.",
                        confirm_needed=True, action=action, card=card, would_apply=payload if action == "edit" else card.get("payload"))
        d = api_decide(cid, DecisionIn(action=action, payload=payload), f.db, f.caller)
        return _out(f, f"Card '{s.title}' is now {d['status']}.", card=d)


# ======================================================================== resources (36.3)


def _policy_documents(f) -> list:
    from app.models.intelligence import KnowledgeDocument
    from app.platform.iam.roles import role_names_for

    need_permission(f.caller, f.db, "copilot.chat.view")
    roles = set(role_names_for(f.db, f.caller.tenant, f.caller.user))
    docs = (f.db.query(KnowledgeDocument).filter(KnowledgeDocument.tenant_id == f.caller.tenant.tenant_id, KnowledgeDocument.status == "active")
            .order_by(KnowledgeDocument.title).all())
    return [d for d in docs if not d.audience_role_names or roles & set(d.audience_role_names)]  # the copilot's own audience rule


@mcp.resource("hra://jobs", name="jobs", title="Job descriptions", mime_type="text/markdown",
              description="The company's jobs with a link to each job's description.")
def jobs_index() -> str:
    from app.public_api.router import list_jobs as api_list

    with tool_call("resource_jobs", "jobs", {}) as f:
        items = api_list(None, f.db, f.caller)["items"]
        lines = [f"- {j['title']} ({j['status']}) - hra://jobs/{j['id']}" for j in items]
        return "# Jobs\n\n" + ("\n".join(lines) if lines else "No jobs yet.")


@mcp.resource("hra://jobs/{job_id}", name="job_description", title="Job description", mime_type="text/markdown",
              description="One job's description (JD).")
def job_description(job_id: str) -> str:
    from app.public_api.router import get_job as api_get

    with tool_call("resource_job", "jobs", {"job_id": job_id}) as f:
        d = api_get(_uuid(job_id, "job_id"), f.db, f.caller)
        meta = " | ".join(x for x in (d.get("department"), d.get("location"), d.get("status")) if x)
        return f"# {d['title']}\n\n{meta}\n\n{d.get('jd_text') or '(No JD yet.)'}"


@mcp.resource("hra://policies", name="policies", title="HR policies", mime_type="text/markdown",
              description="The HR handbook and policy documents the key's owner may read, with their sections.")
def policies_index() -> str:
    from app.models.intelligence import KnowledgeChunk

    with tool_call("resource_policies", "policies", {}) as f:
        out = ["# HR policies"]
        for d in _policy_documents(f):
            heads = [h for (h,) in f.db.query(KnowledgeChunk.heading).filter(KnowledgeChunk.document_id == d.id).order_by(KnowledgeChunk.ordinal).all() if h]
            out.append(f"\n## {d.title} - hra://policies/{d.id}\n" + "\n".join(f"- {h}" for h in dict.fromkeys(heads)))
        return "\n".join(out) if len(out) > 1 else "# HR policies\n\nNo policy documents yet."


@mcp.resource("hra://policies/{document_id}", name="policy", title="HR policy document", mime_type="text/markdown",
              description="One HR policy document, section by section.")
def policy_document(document_id: str) -> str:
    from app.models.intelligence import KnowledgeChunk

    with tool_call("resource_policy", "policies", {"document_id": document_id}) as f:
        did = _uuid(document_id, "document_id")
        doc = next((d for d in _policy_documents(f) if d.id == did), None)
        if doc is None:
            raise ToolError("not_found: No policy document with this id that you may read.")
        f.entity_id = did
        chunks = f.db.query(KnowledgeChunk).filter(KnowledgeChunk.document_id == did).order_by(KnowledgeChunk.ordinal).all()
        return f"# {doc.title}\n\n" + "\n\n".join((f"## {c.heading}\n\n" if c.heading else "") + c.body for c in chunks)


# ======================================================================== prompts (36.3)


@mcp.prompt(name="screen_these_resumes", title="Screen these resumes",
            description="Screen one or more resumes against a job and rank them.")
def screen_these_resumes(job: str) -> list[UserMessage]:
    return [UserMessage(
        f"Screen the resumes I paste next against the job '{job}'. First find the job with list_jobs (or get_job if I gave an "
        "id), then call screen_resume once per resume with that job_id. Rank the candidates by score and give each one's "
        "reasons and missing skills in a short table. Do not add anyone as an applicant unless I ask.")]


@mcp.prompt(name="what_is_waiting_for_me", title="What is waiting for me",
            description="The approval cards waiting for you, grouped, with what each one would do.")
def what_is_waiting_for_me() -> list[UserMessage]:
    return [UserMessage(
        "What is waiting for me in HR Automation? Call list_waiting_cards and group the cards by kind (interview decisions, "
        "offers, jobs to publish, ...). For each, say in one line who or what it is about and what approving it would do. "
        "Do not decide any card unless I say so; when I do, call decide_card without confirm first and show me the answer.")]


@mcp.prompt(name="hiring_status_of_job", title="Hiring status of a job",
            description="Where hiring stands for one job: the funnel, who is waiting, what is next.")
def hiring_status_of_job(job: str) -> list[UserMessage]:
    return [UserMessage(
        f"What is the hiring status of the job '{job}'? Find it with list_jobs, then call hiring_funnel_summary with its job_id "
        "(period 90d), search_candidates with its job_id, and list_waiting_cards for cards about it. Summarise in a few lines: "
        "how many at each stage, who is waiting for a decision, and the next step.")]
