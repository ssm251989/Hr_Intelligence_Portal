"""Part 37.1: interview scheduling settings, the HR mailbox (with its stored credentials) and local import hold ONE row
per company (they were one row per installation, id = 1). Two companies on the same database each get their own row;
nothing of one company is readable from the other (RLS, raw SQL too); the mailbox password stays encrypted."""

import uuid
from contextlib import contextmanager

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.core.crypto import decrypt, encrypt
from app.integrations.hr_email import get_hr_integration
from app.interview_scheduling.storage import get_interview_scheduling_settings
from app.local_import.storage import get_local_import_settings
from app.models.hr_integration import HrIntegration
from app.models.interview_scheduling_settings import InterviewSchedulingSettings
from app.models.local_import_settings import LocalImportSettings
from app.platform.tenancy.context import TENANT_1_ID, TenantContext, reset_current_tenant, set_current_tenant

OTHER = uuid.UUID("00000000-0000-0000-0000-0000000037a1")


def _guc(db, tenant_id) -> None:
    db.execute(text("SELECT set_config('app.tenant_id', :t, true)"), {"t": str(tenant_id)})


@contextmanager
def as_company(db, tenant_id):
    """Switch this test's one session to another company: the TenantContext (ORM filter, inserts) and the RLS
    setting of the open transaction. Getters that commit start a new transaction, which re-applies it itself."""
    token = set_current_tenant(TenantContext(tenant_id=tenant_id, slug="other-co", isolation="shared_rls"))
    _guc(db, tenant_id)
    try:
        yield
    finally:
        reset_current_tenant(token)
        _guc(db, TENANT_1_ID)


@pytest.mark.parametrize("getter,model", [
    (get_interview_scheduling_settings, InterviewSchedulingSettings),
    (get_hr_integration, HrIntegration),
    (get_local_import_settings, LocalImportSettings),
])
def test_each_company_gets_its_own_row(db_session, getter, model):
    mine = getter(db_session)
    assert mine.tenant_id == TENANT_1_ID
    mine_id = mine.id  # read now: after a commit the row is reloaded under the other company's RLS (invisible)
    with as_company(db_session, OTHER):
        theirs = getter(db_session)  # used to hit the primary key (id = 1) -> UniqueViolation
        assert theirs.tenant_id == OTHER
        assert theirs.id != mine_id
        assert getter(db_session).id == theirs.id  # the same row next time, not a new one
        ids = {r[0] for r in db_session.execute(text(f"SELECT tenant_id FROM {model.__tablename__}")).all()}
        assert ids == {OTHER}  # raw SQL: RLS shows only this company's row
    assert getter(db_session).id == mine_id


@pytest.mark.parametrize("model", [InterviewSchedulingSettings, HrIntegration, LocalImportSettings])
def test_one_row_per_company_is_enforced_by_the_database(db_session, model):
    get_interview_scheduling_settings(db_session), get_hr_integration(db_session), get_local_import_settings(db_session)
    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.add(model(tenant_id=TENANT_1_ID))


def test_settings_of_one_company_never_reach_the_other(db_session):
    get_interview_scheduling_settings(db_session).tracker_path = "C:/ctd/tracker.xlsx"
    get_local_import_settings(db_session).ready_to_upload_root = "C:/ctd/ready"
    get_local_import_settings(db_session).scan_interval_minutes = 30
    db_session.commit()
    with as_company(db_session, OTHER):
        assert get_interview_scheduling_settings(db_session).tracker_path is None
        assert get_local_import_settings(db_session).ready_to_upload_root is None
        get_local_import_settings(db_session).scan_interval_minutes = 10
        db_session.commit()
    assert get_local_import_settings(db_session).scan_interval_minutes == 30
    assert get_interview_scheduling_settings(db_session).tracker_path == "C:/ctd/tracker.xlsx"


def test_hr_mailbox_password_stays_encrypted_and_unreadable_across_companies(db_session):
    with as_company(db_session, OTHER):
        row = get_hr_integration(db_session)
        row.smtp_host, row.smtp_username, row.smtp_password = "smtp.other.example", "hr@other.example", encrypt("other-secret-pw")
        db_session.commit()
        stored = db_session.execute(text("SELECT smtp_password FROM hr_integrations")).scalar()
        assert "other-secret-pw" not in stored  # encrypted at rest (MASTER_KEY)
        assert decrypt(stored) == "other-secret-pw"
    # from ctd-techs: neither the ORM nor raw SQL can see the other company's mailbox
    assert get_hr_integration(db_session).smtp_username != "hr@other.example"
    assert db_session.execute(text("SELECT count(*) FROM hr_integrations WHERE tenant_id = :t"), {"t": str(OTHER)}).scalar() == 0
    assert db_session.execute(text("SELECT count(*) FROM hr_integrations WHERE smtp_username = 'hr@other.example'")).scalar() == 0
    # and ctd-techs cannot write a row for the other company either (RLS WITH CHECK)
    with pytest.raises(Exception):
        with db_session.begin_nested():
            db_session.execute(text("UPDATE hr_integrations SET tenant_id = :t"), {"t": str(OTHER)})


def test_reading_the_mailbox_settings_never_creates_a_row(client, db_session, make_auth_headers):
    headers = make_auth_headers("admin")
    db_session.query(HrIntegration).filter(HrIntegration.tenant_id == TENANT_1_ID).delete()
    db_session.commit()
    assert client.get("/hr-inbox/settings", headers=headers).status_code == 200
    assert db_session.query(HrIntegration).filter(HrIntegration.tenant_id == TENANT_1_ID).count() == 0
