"""Part 37.5: two things the live proof on this PC turned up.

- The one-port app (app.web) mounts the API at /_api. Every path rule (tenant-less sign-up, module and licence gates,
  rate limits, idempotency, agency access) must read the API's own path there too, or it is silently skipped.
- Interview scheduling's built-in email templates existed for tenant #1 only, so any other company could not send
  interview times. Every company now gets them (at provisioning, or the first time it needs one); a company's own
  template is never overwritten.
"""

import uuid

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.paths import app_path
from app.models.comms import MessageTemplate
from app.platform.comms.builtin_templates import BUILTIN, ensure_all
from app.platform.comms.templates import TemplateNotFoundError, get_published_template
from app.platform.tenancy.middleware import clear_single_tenant_cache
from tests.test_company_rows import as_company

OTHER = uuid.UUID("00000000-0000-0000-0000-0000000037b5")
KEY = "recruitment.negotiation.interviewer_offer"


class _Req:
    def __init__(self, path, root=""):
        self.url = type("U", (), {"path": path})()
        self.scope = {"root_path": root}


def test_app_path_reads_the_api_path_behind_the_mount():
    assert app_path(_Req("/_api/api/v1/ui/jobs", "/_api")) == "/api/v1/ui/jobs"
    assert app_path(_Req("/_api", "/_api")) == "/"
    assert app_path(_Req("/api/v1/ui/jobs")) == "/api/v1/ui/jobs"


def test_the_gates_see_the_api_path_behind_the_one_port_mount(monkeypatch):
    from app.platform import module_status, modules
    from app.web import app as web

    seen = []
    real_api, real_gate = module_status.reg.module_for_api, modules.module_for_path
    monkeypatch.setattr(module_status.reg, "module_for_api", lambda p, m: seen.append(("activation", p)) or real_api(p, m))
    monkeypatch.setattr(modules, "module_for_path", lambda p: seen.append(("gate", p)) or real_gate(p))
    TestClient(web).get("/_api/api/v1/ui/jobs/pipeline-summary")
    assert ("activation", "/api/v1/ui/jobs/pipeline-summary") in seen
    assert ("gate", "/api/v1/ui/jobs/pipeline-summary") in seen


def test_tenantless_paths_work_behind_the_mount_in_multi_mode(monkeypatch):
    from app.web import app as web

    monkeypatch.setattr(settings, "TENANCY_MODE", "multi")
    clear_single_tenant_cache()
    try:
        r = TestClient(web).get("/_api/healthz", headers={"Host": "localhost"})
        assert r.status_code == 200, r.text
    finally:
        clear_single_tenant_cache()


def test_every_company_gets_the_built_in_interview_templates(db_session):
    with as_company(db_session, OTHER):
        assert not db_session.query(MessageTemplate).filter(MessageTemplate.tenant_id == OTHER).count()
        t = get_published_template(db_session, OTHER, KEY)  # made the first time it is needed
        assert t.tenant_id == OTHER and t.status == "published" and t.subject_tpl == BUILTIN[KEY]["subject_tpl"]
        assert get_published_template(db_session, OTHER, KEY).id == t.id  # not made twice
        assert ensure_all(db_session, OTHER) == len(BUILTIN) - 1  # provisioning: the rest
        assert ensure_all(db_session, OTHER) == 0
        with pytest.raises(TemplateNotFoundError):
            get_published_template(db_session, OTHER, "not.a.builtin.key")


def test_a_company_template_is_never_replaced_by_the_built_in_one(db_session):
    with as_company(db_session, OTHER):
        db_session.add(MessageTemplate(tenant_id=OTHER, key=KEY, channel="email", locale="en", version=1, status="draft",
                                       subject_tpl="Our own", html_tpl="<p>own</p>", text_tpl="own", variables_schema_json={}))
        db_session.flush()
        with pytest.raises(TemplateNotFoundError):  # the company has its own (unpublished) one: nothing is made for it
            get_published_template(db_session, OTHER, KEY)
        assert db_session.query(MessageTemplate).filter(MessageTemplate.tenant_id == OTHER, MessageTemplate.key == KEY).count() == 1
