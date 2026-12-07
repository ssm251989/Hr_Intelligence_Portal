"""Part 36: the MCP server (/mcp). The real app and middlewares answer JSON-RPC over Streamable HTTP; every tool is
checked for the key (auth), its scope, the company boundary, the same answer as the screen / public API, masking,
the audit row and metering, and decide_card's confirm. The AI is replaced where a tool would call it."""

import json
import uuid
from datetime import date, timedelta

import pytest

from app.mcp import context as mcp_context
from app.models.application import Application
from app.models.audit_log import AuditLog
from app.models.intelligence import AgentSuggestion
from app.models.job_role import JobRole
from app.models.public_api import ApiUsage
from tests.test_public_api import API, _application, _jd_card, _job, _key, _request_tenant, _tenant, api, owner  # noqa: F401 -- fixtures

from tests.conftest import _create_user

ALL = ("jobs", "candidates", "screening", "scheduling", "cards", "onboarding", "policies")


@pytest.fixture(autouse=True)
def _same_session(db_session, monkeypatch):
    monkeypatch.setattr(mcp_context, "SESSION_FACTORY", lambda: db_session)


def rpc(api, headers, method, params=None):
    return api.post("/mcp", headers={**headers, "Accept": "application/json, text/event-stream", "Content-Type": "application/json"},
                    json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}})


def call(api, headers, tool, **args):
    """(ok, structured result or the error text)."""
    r = rpc(api, headers, "tools/call", {"name": tool, "arguments": args})
    assert r.status_code == 200, r.text
    res = r.json()["result"]
    if res.get("isError"):
        return False, res["content"][0]["text"]
    return True, res.get("structuredContent") or json.loads(res["content"][0]["text"])


# ---------------------------------------------------------------- server, auth, scope


def test_lists_tools_resources_and_prompts_with_plain_descriptions(api, db_session, owner):
    _, h = _key(db_session, owner, scopes=ALL)
    init = rpc(api, h, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}})
    assert init.status_code == 200 and init.json()["result"]["serverInfo"]["name"] == "HR Automation"
    tools = {t["name"]: t for t in rpc(api, h, "tools/list").json()["result"]["tools"]}
    assert set(tools) == {"search_candidates", "get_application", "get_journey", "list_jobs", "get_job", "list_waiting_cards",
                          "hiring_funnel_summary", "who_joins", "policy_answer", "screen_resume", "draft_jd", "create_job",
                          "add_application", "send_interview_times", "decide_card"}
    assert all(t["description"] and "Scope:" in t["description"] for t in tools.values())
    assert "never publishes" in tools["create_job"]["description"] and "confirm=true" in tools["decide_card"]["description"]
    assert tools["list_jobs"]["annotations"]["readOnlyHint"] is True
    assert not any(n.startswith(("delete", "remove")) for n in tools)  # 36.4: nothing deletes
    prompts = {p["name"] for p in rpc(api, h, "prompts/list").json()["result"]["prompts"]}
    assert prompts == {"screen_these_resumes", "what_is_waiting_for_me", "hiring_status_of_job"}
    uris = {r["uri"] for r in rpc(api, h, "resources/list").json()["result"]["resources"]}
    assert {"hra://jobs", "hra://policies"} <= uris


@pytest.mark.parametrize("header,code", [({}, "missing_key"), ({"Authorization": "Bearer nope"}, "invalid_key")])
def test_a_missing_or_wrong_key_is_refused_before_any_mcp_message(api, header, code):
    r = rpc(api, header, "tools/list")
    assert r.status_code == 401 and r.json()["error"]["code"] == code and r.headers["www-authenticate"] == "Bearer"


def test_a_revoked_key_stops_working(api, db_session, owner):
    from app.public_api import keys as key_service

    row, h = _key(db_session, owner, scopes=("jobs",))
    assert call(api, h, "list_jobs")[0]
    key_service.revoke(db_session, row)
    assert rpc(api, h, "tools/list").status_code == 401


def test_each_tool_needs_its_public_api_scope(api, db_session, owner):
    a = _application(db_session, owner)
    _, h = _key(db_session, owner, scopes=("jobs",))
    for tool, args in [("get_application", {"application_id": str(a.id)}), ("list_waiting_cards", {}), ("who_joins", {}),
                       ("policy_answer", {"question": "leave policy"}), ("screen_resume", {"resume_text": "x" * 50, "jd_text": "y" * 50})]:
        ok, text = call(api, h, tool, **args)
        assert not ok and text.split(": ", 1)[1].startswith("missing_scope"), (tool, text)


def test_the_module_must_be_active(api, db_session, owner, monkeypatch):
    from app.platform import module_status

    monkeypatch.setattr(module_status, "is_active", lambda db, tenant, key: key != "jobs")
    _, h = _key(db_session, owner, scopes=("jobs",))
    ok, text = call(api, h, "list_jobs")
    assert not ok and "module_not_active" in text


def test_rate_limit_and_metering_are_shared_with_the_public_api(api, db_session, owner, monkeypatch):
    from app.platform.settings.resolver import SettingsService

    real = SettingsService.get
    monkeypatch.setattr(SettingsService, "get", lambda self, key, ctx=None, *a, **k: 2 if key == "platform.api.rate_limit_per_minute" else real(self, key, ctx, *a, **k))
    row, h = _key(db_session, owner, scopes=("jobs",))
    assert api.get(f"{API}/jobs", headers=h).status_code == 200  # 1 (public API)
    assert call(api, h, "list_jobs")[0]  # 2 (MCP)
    ok, text = call(api, h, "list_jobs")  # 3 -> over the shared budget
    assert not ok and "rate_limited" in text
    usage = db_session.query(ApiUsage).filter(ApiUsage.api_key_id == row.id).all()
    assert {(u.method, u.endpoint, u.status_code) for u in usage} >= {("MCP", "mcp/list_jobs", 200), ("MCP", "mcp/list_jobs", 429)}


def test_every_call_is_audited_with_the_key_name(api, db_session, owner):
    a = _application(db_session, owner)
    row, h = _key(db_session, owner, scopes=("candidates",))
    assert call(api, h, "get_application", application_id=str(a.id))[0]
    log = db_session.query(AuditLog).filter(AuditLog.action == "mcp_get_application").order_by(AuditLog.created_at.desc()).first()
    assert log is not None and log.actor == "mcp:ATS" and log.entity_id == a.id
    assert log.details["key_name"] == "ATS" and log.details["key_prefix"] == row.prefix and log.details["acts_as"] == owner.email


# ---------------------------------------------------------------- read tools = the public API / the screen


def test_get_application_and_journey_equal_the_public_api(api, db_session, owner):
    from app.hr_agents.autopilot.core import Run, record

    a = _application(db_session, owner)
    record(db_session, _tenant(), Run("event", "x"), agent="screening", action="propose_shortlist", outcome="proposed", entity_type="application",
           entity_id=a.id, summary="Prepared a shortlist card")
    _, h = _key(db_session, owner, scopes=("candidates",))
    ok, d = call(api, h, "get_application", application_id=str(a.id))
    by_api = api.get(f"{API}/applications/{a.id}", headers=h).json()
    assert ok and {k: d[k] for k in by_api} == by_api and d["summary"].startswith("Status: screened. Next step: Waiting for the shortlist decision.")
    ok, j = call(api, h, "get_journey", application_id=str(a.id))
    assert ok and j["items"] == api.get(f"{API}/applications/{a.id}/journey", headers=h).json()["items"]


def test_another_companys_or_unknown_ids_are_not_found(api, db_session, owner):
    _, h = _key(db_session, owner, scopes=ALL)
    for tool, field in [("get_application", "application_id"), ("get_job", "job_id"), ("get_journey", "application_id")]:
        ok, text = call(api, h, tool, **{field: str(uuid.uuid4())})
        assert not ok and "not_found" in text
    ok, text = call(api, h, "get_application", application_id="not-an-id")
    assert not ok and "invalid" in text


def test_a_key_works_only_in_its_own_company(db_session, owner, monkeypatch):
    from app.mcp import server
    from app.platform.tenancy.context import TenantContext
    from app.public_api import keys as key_service

    _, full = key_service.create_key(db_session, _request_tenant(db_session), owner, name="ATS", scopes=["jobs"])
    other = TenantContext(tenant_id=uuid.uuid4(), slug="other-co", isolation="dedicated_db")
    monkeypatch.setattr(mcp_context, "STDIO_CALLER", mcp_context.McpCaller(tenant=other, raw_key=full))
    with pytest.raises(Exception, match="invalid_key"):
        server.list_jobs()


def test_jobs_tools_equal_the_public_api_and_the_band_needs_sensitive(api, db_session, owner):
    job = _job(db_session, owner)
    _, h = _key(db_session, owner, scopes=("jobs",))
    ok, listed = call(api, h, "list_jobs")
    assert ok and listed["items"] == api.get(f"{API}/jobs", headers=h).json()["items"]
    ok, one = call(api, h, "get_job", job_id=str(job.id))
    assert ok and one["salary_band"] is None and one["title"] == job.title
    _, hs = _key(db_session, owner, scopes=("jobs", "sensitive"))
    assert call(api, hs, "get_job", job_id=str(job.id))[1]["salary_band"] == {"min": 800000, "max": 1200000}


def test_search_candidates_masks_contact_details_without_sensitive(api, db_session, owner):
    a = _application(db_session, owner)
    from app.models.candidate import Candidate

    email = db_session.get(Candidate, a.candidate_id).email
    _, h = _key(db_session, owner, scopes=("candidates",))
    ok, d = call(api, h, "search_candidates", query="Meera", job_id=str(a.job_role_id))
    assert ok and d["total"] == 1 and d["items"][0]["application_id"] == str(a.id) and d["items"][0]["name"] == "Meera Iyer"
    assert d["items"][0]["email"] == f"m***@{email.split('@')[1]}"
    _, hs = _key(db_session, owner, scopes=("candidates", "sensitive"))
    assert call(api, hs, "search_candidates", query="Meera", job_id=str(a.job_role_id))[1]["items"][0]["email"] == email


def test_search_candidates_follows_the_screens_staff_rule(api, db_session):
    employee = _create_user(db_session, role="employee", email=f"emp-{uuid.uuid4().hex[:6]}@example.com")
    _, h = _key(db_session, employee, scopes=("candidates",))
    ok, text = call(api, h, "search_candidates", query="a")
    assert not ok and "forbidden" in text


def test_waiting_cards_equal_the_public_api(api, db_session, owner):
    job = _job(db_session, owner, jd_text=None, status="draft")
    card = _jd_card(db_session, job, "JD text")
    _, h = _key(db_session, owner, scopes=("cards",))
    ok, d = call(api, h, "list_waiting_cards")
    assert ok and str(card.id) in {c["id"] for c in d["items"]}
    assert {c["id"] for c in d["items"]} == {c["id"] for c in api.get(f"{API}/cards", headers=h).json()["items"]}


def test_hiring_funnel_equals_the_home_screen(api, db_session, owner, client):
    _application(db_session, owner)
    _, h = _key(db_session, owner, scopes=("candidates",))
    ok, d = call(api, h, "hiring_funnel_summary", period="30d")
    screen = client.get("/api/v1/home/funnel", params={"period": "30d"}).json()
    assert ok and [(s["stage"], s["count"]) for s in d["stages"]] == [(s["key"], s["count"]) for s in screen["stages"]]
    assert d["summary"].startswith("Last 30d: applied ")


def test_hiring_funnel_needs_the_pipeline_permission(api, db_session):
    employee = _create_user(db_session, role="employee", email=f"emp-{uuid.uuid4().hex[:6]}@example.com")
    _, h = _key(db_session, employee, scopes=("candidates",))
    ok, text = call(api, h, "hiring_funnel_summary")
    assert not ok and "recruitment.pipeline.view" in text


def test_who_joins_filters_the_onboarding_board_by_date(api, db_session, owner, monkeypatch):
    from app.experience import ui_onboarding_router

    soon, later = date.today() + timedelta(days=5), date.today() + timedelta(days=60)
    monkeypatch.setattr(ui_onboarding_router, "board", lambda lang, db, current_user: {"cards": [
        {"case_id": "c1", "name": "Asha Verma", "email": "asha@example.com", "role": "Developer", "joining_date": soon.isoformat()},
        {"case_id": "c2", "name": "Ravi Menon", "email": "ravi@example.com", "role": "Tester", "joining_date": later.isoformat()}],
        "recent_joiners": []})
    _, h = _key(db_session, owner, scopes=("onboarding",))
    ok, d = call(api, h, "who_joins")
    assert ok and [p["case_id"] for p in d["people"]] == ["c1"] and d["people"][0]["email"] == "a***@example.com"
    ok, d = call(api, h, "who_joins", date_from=date.today().isoformat(), date_to=(date.today() + timedelta(days=90)).isoformat())
    assert [p["case_id"] for p in d["people"]] == ["c1", "c2"]
    assert "before" in call(api, h, "who_joins", date_from=later.isoformat(), date_to=soon.isoformat())[1]


def test_policy_answer_gives_the_section_it_came_from(api, db_session, owner):
    from app.models.intelligence import KnowledgeChunk, KnowledgeDocument

    doc = KnowledgeDocument(tenant_id=_request_tenant(db_session).tenant_id, title="Quokka Leave Policy", status="active")
    db_session.add(doc)
    db_session.commit()
    db_session.add(KnowledgeChunk(tenant_id=doc.tenant_id, document_id=doc.id, ordinal=0, heading="Quokka leave",
                                  body="Every employee gets twelve days of quokka leave a year. Quokka leave cannot be carried forward."))
    db_session.commit()
    _, h = _key(db_session, owner, scopes=("policies",))
    ok, d = call(api, h, "policy_answer", question="How many days of quokka leave do I get?")
    assert ok and d["passages"][0]["document"] == "Quokka Leave Policy" and d["passages"][0]["section"] == "Quokka leave"
    assert d["summary"] == "Found in 'Quokka Leave Policy', section 'Quokka leave'." and d["passages"][0]["resource"] == f"hra://policies/{doc.id}"
    body = rpc(api, h, "resources/read", {"uri": f"hra://policies/{doc.id}"}).json()["result"]["contents"][0]["text"]
    assert body.startswith("# Quokka Leave Policy") and "## Quokka leave" in body
    index = rpc(api, h, "resources/read", {"uri": "hra://policies"}).json()["result"]["contents"][0]["text"]
    assert f"hra://policies/{doc.id}" in index and "- Quokka leave" in index


# ---------------------------------------------------------------- act tools


def test_screen_resume_equals_the_public_screening(api, db_session, owner, monkeypatch):
    import app.ai_services.resume_matcher as matcher
    import app.ai_services.resume_parser as parser

    monkeypatch.setattr(parser, "parse_resume", lambda text, data=None, name=None: {"skills": ["python"], "certificates": [], "location": "Chennai"})
    monkeypatch.setattr(matcher, "match_resume", lambda jd, parsed, loc=None, job_loc=None: {"match_score": 74, "location_score": 100, "recommendation": "Good backend fit"})
    job = _job(db_session, owner)
    before = db_session.query(Application).count()
    _, h = _key(db_session, owner, scopes=("screening",))
    resume = "Kiran Das, Chennai. Python developer for five years: Django services, REST APIs, PostgreSQL, pytest, code reviews."
    ok, d = call(api, h, "screen_resume", resume_text=resume, job_id=str(job.id))
    by_api = api.post(f"{API}/screenings", headers=h, data={"resume_text": resume, "job_id": str(job.id)}).json()
    assert ok and {k: d[k] for k in by_api} == by_api and d["summary"] == "Score 74/100. Good backend fit"
    assert db_session.query(Application).count() == before
    monkeypatch.setattr(matcher, "match_resume", lambda jd, parsed, loc=None, job_loc=None: {"match_score": 90, "recommendation": "strong_fit"})
    assert call(api, h, "screen_resume", resume_text=resume, job_id=str(job.id))[1]["summary"] == "Score 90/100. Strong fit"  # proof 36.6
    audit = db_session.query(AuditLog).filter(AuditLog.action == "mcp_screen_resume").first()
    assert resume not in str(audit.details) and audit.details["arguments"]["resume_text"] == f"({len(resume)} characters)"  # no resume in the log


def test_create_job_is_a_draft_and_never_published(api, db_session, owner):
    _, h = _key(db_session, owner, scopes=("jobs",))
    ok, d = call(api, h, "create_job", title="MCP Backend Engineer", location="Chennai", must_have_skills=["python"])
    job = db_session.get(JobRole, uuid.UUID(d["id"]))
    assert ok and job is not None and job.title == "MCP Backend Engineer" and not (job.published_platforms or {})
    assert "not published" in d["summary"]
    interviewer = _create_user(db_session, role="interviewer", email=f"iv-{uuid.uuid4().hex[:6]}@example.com")
    _, hi = _key(db_session, interviewer, scopes=("jobs",))
    assert "recruiter or an admin" in call(api, hi, "create_job", title="Not allowed")[1]


def test_draft_jd_uses_the_job_agents_drafting(api, db_session, owner, monkeypatch):
    from types import SimpleNamespace

    from app.platform.ai import governance

    monkeypatch.setattr(governance, "feature_enabled", lambda db, tenant, f: True)
    monkeypatch.setattr(governance, "governed_complete", lambda db, tenant, **kw: SimpleNamespace(text="Drafted JD", decision_log_id=None))
    _, h = _key(db_session, owner, scopes=("jobs",))
    ok, d = call(api, h, "draft_jd", title="Data Analyst", must_have_skills=["sql"])
    assert ok and d["jd_text"] == "Drafted JD"


def test_add_application_goes_through_the_careers_path(api, db_session, owner, monkeypatch):
    import base64

    from app.public import router as careers
    from tests.test_public import _make_docx_bytes

    monkeypatch.setattr(careers, "_parse_resume_in_background", lambda *a, **k: None)  # no AI in the test
    job = _job(db_session, owner)
    _, h = _key(db_session, owner, scopes=("candidates",))
    args = dict(job_id=str(job.id), full_name="Lakshmi Rao", email=f"lakshmi-{uuid.uuid4().hex[:6]}@example.com",
                resume_base64=base64.b64encode(_make_docx_bytes("Lakshmi Rao resume")).decode(), resume_filename="lakshmi.docx",
                consent=True, consent_text="I agree that my data is processed for this job.", expected_ctc=900000, notice_period_days=30)
    ok, d = call(api, h, "add_application", **args)
    assert ok, d
    app_row = db_session.get(Application, uuid.UUID(d["application_id"]))
    assert app_row is not None and app_row.job_role_id == job.id
    assert not call(api, h, "add_application", **{**args, "consent": False})[0]
    assert "base64" in call(api, h, "add_application", **{**args, "resume_base64": "%%%"})[1]


def test_send_interview_times_is_the_screens_button(api, db_session, owner, monkeypatch):
    from app.interview_scheduling import automation

    calls = []
    monkeypatch.setattr(automation, "start", lambda db, t, a, u, **kw: calls.append((a.id, u.id, kw)) or {"outcome": "started"})
    a = _application(db_session, owner, status="hr_selected")
    _, h = _key(db_session, owner, scopes=("scheduling",))
    ok, d = call(api, h, "send_interview_times", application_id=str(a.id))
    assert ok and calls == [(a.id, owner.id, {"trigger": "send_now", "force": True})] and d["summary"] == "Interview times: started."


def test_decide_card_changes_nothing_without_confirm_then_equals_the_screen(api, db_session, owner, client):
    job_a, job_b = _job(db_session, owner, jd_text=None, status="draft"), _job(db_session, owner, jd_text=None, status="draft")
    card_a, card_b = _jd_card(db_session, job_a, "JD text"), _jd_card(db_session, job_b, "JD text")
    _, h = _key(db_session, owner, scopes=("cards",))
    ok, preview = call(api, h, "decide_card", card_id=str(card_a.id), action="approve")
    db_session.refresh(card_a)
    db_session.refresh(job_a)
    assert ok and preview["confirm_needed"] is True and preview["summary"].startswith("Nothing changed yet.")
    assert card_a.status == "pending" and job_a.jd_text is None

    ok, done = call(api, h, "decide_card", card_id=str(card_a.id), action="approve", confirm=True)
    by_screen = client.post(f"/api/v1/intelligence/agents/suggestions/{card_b.id}/decision", json={"action": "approve"})
    db_session.refresh(job_a)
    db_session.refresh(job_b)
    assert ok and done["card"]["status"] == by_screen.json()["status"] == "approved" and job_a.jd_text == job_b.jd_text == "JD text"
    ok, text = call(api, h, "decide_card", card_id=str(card_a.id), action="approve", confirm=True)
    assert not ok and "already approved" in text
    log = db_session.query(AuditLog).filter(AuditLog.action == "mcp_decide_card", AuditLog.entity_id == card_a.id).all()
    assert {entry.details["arguments"]["confirm"] for entry in log} == {False, True}


def test_decide_card_only_for_cards_the_owner_may_decide(api, db_session, owner):
    card = _jd_card(db_session, _job(db_session, owner, jd_text=None, status="draft"), "Draft")
    interviewer = _create_user(db_session, role="interviewer", email=f"iv-{uuid.uuid4().hex[:6]}@example.com")
    _, hi = _key(db_session, interviewer, scopes=("cards",))
    ok, text = call(api, hi, "decide_card", card_id=str(card.id), action="approve")  # even the preview is refused
    assert not ok and "may not decide" in text
    _, h = _key(db_session, owner, scopes=("cards",))
    assert "payload" in call(api, h, "decide_card", card_id=str(card.id), action="edit", confirm=True)[1]


# ---------------------------------------------------------------- stdio and the one-port app


def test_stdio_uses_the_configured_key_and_company(db_session, owner, monkeypatch):
    from app.mcp import server
    from app.platform.tenancy.context import reset_current_tenant, set_current_tenant

    job = _job(db_session, owner)
    tenant = _request_tenant(db_session)
    token = set_current_tenant(tenant)
    try:
        from app.public_api import keys as key_service

        _, full = key_service.create_key(db_session, tenant, owner, name="Desktop", scopes=["jobs"])
    finally:
        reset_current_tenant(token)
    monkeypatch.setattr(mcp_context, "STDIO_CALLER", mcp_context.McpCaller(tenant=tenant, raw_key=full))
    assert str(job.id) in {j["id"] for j in server.list_jobs()["items"]}
    monkeypatch.setattr(mcp_context, "STDIO_CALLER", None)
    with pytest.raises(Exception, match="unauthorized"):
        server.list_jobs()


def test_the_one_port_app_serves_mcp_at_the_root():
    from starlette.routing import Route

    from app import web

    assert {r.path for r in web.app.routes if isinstance(r, Route)} >= {"/mcp", "/mcp/"}


# ---------------------------------------------------------------- Settings > Developers > MCP (36.5)


def test_developers_page_shows_the_mcp_url_tools_and_last_calls(api, db_session, owner, client):
    a = _application(db_session, owner)
    _, h = _key(db_session, owner, scopes=("candidates",))
    assert call(api, h, "get_application", application_id=str(a.id))[0]
    r = client.get("/api/v1/ui/developers/mcp")
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["path"] == "/mcp" and d["stdio"] == "python -m app.mcp" and d["company"]
    scopes = {t["name"]: t["scope"] for t in d["tools"]}
    assert scopes["get_application"] == "candidates" and scopes["decide_card"] == "cards" and scopes["policy_answer"] == "policies"
    assert all(scopes.values())  # every tool says which scope it needs
    assert {"hra://jobs", "hra://policies", "hra://jobs/{job_id}", "hra://policies/{document_id}"} <= set(d["resources"])
    assert d["calls"][0]["tool"] == "get_application" and d["calls"][0]["key"] == "ATS" and d["calls"][0]["status"] == 200


def test_developers_mcp_section_is_for_admins_only(anonymous_client, make_auth_headers):
    r = anonymous_client.get("/api/v1/ui/developers/mcp", headers=make_auth_headers(role="recruiter"))
    assert r.status_code == 403
