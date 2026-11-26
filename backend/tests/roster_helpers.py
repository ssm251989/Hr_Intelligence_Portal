"""Part 34.1: interviewer pools for tests, in the app's own tables.

Part 17.12 moved the interviewer pool, the interviewers' emails and their availability out of the Excel tracker into
the app (app/interview_scheduling/roster.py: interviewer_pools + interviewer_availability). Older tests wrote a row
into the tracker's "Interviewer Pool" sheet; they now call add_pool() instead. The `app_roster` fixture (import it
into a test module; it is autouse) makes the roster read through the test's own session - its rows are uncommitted
inside the test's rolled-back transaction - and switches the dev company's own pools off for the test.
"""

import re
import uuid

import pytest

_STATE: dict = {}


@pytest.fixture(autouse=True)
def app_roster(db_session, monkeypatch):
    from app.interview_scheduling import roster
    from app.models.interviewer_pool import InterviewerPool
    from app.platform.tenancy.context import TENANT_1_ID

    class _Shared:  # roster's own SessionLocal() would not see this test's uncommitted rows
        def __getattr__(self, name):
            return getattr(db_session, name)

        def close(self):
            pass

    monkeypatch.setattr(roster, "_session", lambda: _Shared())
    monkeypatch.setattr(roster, "_NAME_TO_EMAIL", {})
    db_session.query(InterviewerPool).filter(InterviewerPool.tenant_id == TENANT_1_ID).update({"active": False})
    db_session.flush()
    _STATE.clear()
    _STATE["db"] = db_session
    yield
    _STATE.clear()


def email_for(name: str) -> str:
    """The email add_pool gives a pool member (stable per name within a test)."""
    emails = _STATE.setdefault("emails", {})
    if name not in emails:
        emails[name] = f"{re.sub(r'[^a-z0-9]+', '.', name.lower()).strip('.')}.{uuid.uuid4().hex[:6]}@example.com"
    return emails[name]


def add_pool(job_title: str, names) -> None:
    """The pool for `job_title`, people tried in this order (a name list, or "A, B" as in the old Excel cell)."""
    from app.models.interviewer_availability import InterviewerAvailability
    from app.models.interviewer_pool import InterviewerPool

    if isinstance(names, str):
        names = [n.strip() for n in names.split(",") if n.strip()]
    from app.models.job_role import JobRole

    db = _STATE["db"]
    # the roster finds a pool through its job (the old Excel row was keyed by the title alone): make sure one exists
    if not db.query(JobRole).filter(JobRole.title == job_title).first():
        db.add(JobRole(title=job_title, status="draft"))
    for name in names:
        db.add(InterviewerAvailability(interviewer_email=email_for(name), interviewer_name=name))
    db.add(InterviewerPool(name=f"Pool for {job_title}", skills_json=[job_title], member_emails_json=[email_for(n) for n in names]))
    db.flush()
