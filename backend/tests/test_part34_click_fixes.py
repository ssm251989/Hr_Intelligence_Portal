"""Part 34.3: one test per bug the click crawler found (docs/ui/PART34_CLICK_REPORT.md). Each one failed before its fix."""

from sqlalchemy import text

from app.models.user import User


def _me(db_session, email="test-admin@example.com") -> User:
    return db_session.query(User).filter(User.email == email).one()


# ---------------------------------------------------------------- Candidate emails (/hr-inbox) answered 500
def test_candidate_emails_list_survives_a_failed_mailbox_lookup(client, db_session, monkeypatch):
    """The mailbox check failing on the database (the sandbox can't see the one-row hr_integrations table, Part 30
    decision 3) left the session broken, so the list query after it raised -> 500 "Something went wrong"."""
    import app.integrations.hr_email as hr_email

    def broken_lookup(db):
        db.execute(text("select 1/0"))  # any database error inside the lookup

    monkeypatch.setattr(hr_email, "get_hr_integration", broken_lookup)
    r = client.get("/api/v1/ui/candidate-emails", params={"tab": "needs_action", "page": 1, "page_size": 25})
    assert r.status_code == 200, r.text


# ---------------------------------------------------------------- Settings > Users: an admin could demote themselves
def test_admin_cannot_change_their_own_role(client, db_session):
    """Picking another role in your own row took your admin rights away at once (the crawl locked the sandbox admin
    out this way). Switching off your own account was already refused; changing your own role now is too."""
    db_session.add(User(email="other-admin-p34@example.com", hashed_password="x", role="admin"))
    db_session.commit()
    me = _me(db_session)
    r = client.patch(f"/api/v1/ui/users/{me.id}", json={"role": "recruiter"})
    assert r.status_code == 400, r.text
    db_session.refresh(me)
    assert me.role == "admin"
    # your own name can still be changed
    assert client.patch(f"/api/v1/ui/users/{me.id}", json={"full_name": "Test Admin"}).status_code == 200


# ---------------------------------------------------------------- HR agents: "Open" on a job went to "Page not found"
def test_agent_activity_job_link_opens_the_job():
    """The app opens a job at /jobs?view=<id> (there is no /jobs/<id> page): "Open" in "What the agents did" and the
    job agent's own link both pointed at /jobs/<id> -> "Page not found"."""
    import uuid

    from app.hr_agents.autopilot_router import _link
    from app.models.autopilot import AgentActivity

    jid = uuid.uuid4()
    assert _link(AgentActivity(entity_type="job_role", entity_id=jid, details={})) == f"/jobs?view={jid}"


def test_job_agent_link_opens_the_job(client, db_session):
    from app.hr_agents.tools import AgentContext, create_job_draft
    from app.platform.tenancy.context import require_current_tenant

    ctx = AgentContext(db=db_session, tenant=require_current_tenant(), user=_me(db_session))
    out = create_job_draft(ctx, title="Part 34 agent draft")
    assert ctx.links == [{"label": "Part 34 agent draft", "path": f"/jobs?view={out['job_id']}"}]


# ---------------------------------------------------------------- HR agents: "Read" on someone else's briefing -> "Not found"
def test_activity_list_shows_only_your_own_briefings(client, db_session, make_auth_headers):
    """A morning briefing is personal: opening someone else's answers 404 (by design), yet the list showed every
    briefing with a "Read" button -> the recruiter and hiring manager clicked "Read" and got "Not found"."""
    from app.models.autopilot import AgentActivity
    from app.platform.tenancy.context import require_current_tenant

    tid = require_current_tenant().tenant_id
    rec_headers = make_auth_headers(role="recruiter", email="p34-rec@example.com")
    rec = _me(db_session, "p34-rec@example.com")
    admin = _me(db_session)
    for owner in (admin, rec):
        db_session.add(AgentActivity(tenant_id=tid, agent="briefing", trigger="schedule", action="morning_briefing", outcome="done",
                                     entity_type="user", entity_id=owner.id, summary=f"briefing for {owner.email}"))
    db_session.commit()
    items = client.get("/api/v1/ui/autopilot/activity?agent=briefing", headers=rec_headers).json()["items"]
    assert {i["entity_id"] for i in items} == {str(rec.id)}
    for i in items:  # every "Read" the recruiter sees opens
        assert client.get(f"/api/v1/ui/autopilot/activity/{i['id']}", headers=rec_headers).status_code == 200
    # an admin (Settings: configure) still sees them all
    assert {str(admin.id), str(rec.id)} <= {i["entity_id"] for i in client.get("/api/v1/ui/autopilot/activity?agent=briefing").json()["items"]}


# ---------------------------------------------------------------- Settings > Job boards: "Connect LinkedIn" -> LinkedIn error page
def test_linkedin_connect_says_so_when_no_linkedin_app_is_set_up(client, monkeypatch):
    """With no LinkedIn app on the server (LINKEDIN_CLIENT_ID empty) the button sent people to LinkedIn with
    client_id= (empty) and LinkedIn showed its own error page. Now the card shows a plain message instead."""
    from app.core.config import settings

    monkeypatch.setattr(settings, "LINKEDIN_CLIENT_ID", "")
    r = client.get("/integrations/linkedin/connect")
    assert r.status_code == 409, r.text
    assert "LinkedIn" in r.json()["detail"]


# ---------------------------------------------------------------- Settings > Mailboxes: "Something went wrong"
def test_reading_hr_inbox_settings_never_writes(client, db_session):
    """GET /hr-inbox/settings created the one-row hr_integrations row when it couldn't see it. For the sandbox (a
    shared-RLS company, Part 30 decision 3) the row exists but is hidden, so that insert hit the duplicate id -> 500 and
    the Mailboxes page showed "Something went wrong". Reading now shows empty settings and writes nothing."""
    from app.models.hr_integration import HrIntegration

    db_session.query(HrIntegration).delete()
    db_session.commit()
    r = client.get("/hr-inbox/settings")
    assert r.status_code == 200, r.text
    assert r.json()["smtp_host"] is None
    assert db_session.query(HrIntegration).count() == 0
