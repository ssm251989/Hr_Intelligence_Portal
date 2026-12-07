import os
import uuid

# Part 13: the whole suite shares one process-local rate-limit counter; tests that exercise
# the limiter itself enable it explicitly via monkeypatch.
os.environ.setdefault("RATE_LIMIT_ENABLED", "false")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app.models  # noqa: F401  -- registers all models on Base.metadata
from app.core.config import settings
from app.core.database import get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.user import User
from app.platform.tenancy.context import TenantContext, TENANT_1_ID, reset_current_tenant, set_current_tenant

# The app's own runtime DSN (a non-superuser role -- RLS actually applies to it, unlike
# settings.DATABASE_URL's Postgres superuser, which Postgres always exempts from row
# security regardless of FORCE). Tests run against the real RLS policies, not a
# superuser connection that would silently make them a no-op.
engine = create_engine(settings.APP_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine)


@pytest.fixture(autouse=True)
def _isolate_uploads(tmp_path, monkeypatch):
    # Part 37.4: every company file goes through app.platform.files.store (<root>/<tenant_id>/<kind>/<name>)
    monkeypatch.setattr("app.platform.files.store.ROOT", tmp_path / "files")
    monkeypatch.setattr("app.onboarding.portal.UPLOAD_DIR", tmp_path / "onboarding")
    monkeypatch.setattr("app.recruitment.joining_docs.UPLOAD_DIR", tmp_path / "joining-docs")
    monkeypatch.setattr("app.experience.media_router.MEDIA_DIR", tmp_path / "media")
    monkeypatch.setattr("app.employees.exit_checklist.UPLOADS", tmp_path / "exit")
    monkeypatch.setattr("app.copilot.policies.POLICY_DIR", tmp_path / "policies")
    monkeypatch.setattr("app.copilot.policies._storage", lambda: None)
    # Part G's ready-to-upload/already-uploaded roots are DB-configured (local_import_
    # settings), not fixed module paths -- nothing to isolate here globally. Tests that
    # exercise the scan configure their own tmp_path roots via that settings row (see
    # test_local_import.py's configured_roots fixture), isolated the same way every other
    # DB row is: db_session's own rolled-back transaction.


@pytest.fixture(autouse=True)
def _default_tenant_context():
    """Part 2: every existing test implicitly assumes "the" tenant (#1) -- this mirrors
    what TenantResolverMiddleware sets for every real request under TENANCY_MODE=single,
    so TenantOwned's before_insert auto-populate hook (and anything else that reads
    get_current_tenant()) behaves the same in a test that builds rows directly via
    db_session as it does for a real request. A test that goes through `client`
    (TestClient -> the real middleware stack) gets this OVERWRITTEN by the middleware's own
    control-plane lookup for the duration of that request, which resolves to the same
    tenant #1 anyway (see hrctl.tenant's bootstrap-existing, already run once for this
    repo's own dev control-plane database)."""
    token = set_current_tenant(TenantContext(tenant_id=TENANT_1_ID, slug="tenant1-test", isolation="dedicated_db"))
    yield
    reset_current_tenant(token)


@pytest.fixture(autouse=True)
def _licence_not_enforced(request, monkeypatch):
    """Part 32: suites that are not about the CTD licence run as an approved company; tests marked `licence` see the
    real rules (signed approvals, the lock)."""
    from app.platform.licence import state as licence

    if not request.node.get_closest_marker("licence"):
        monkeypatch.setattr(licence, "_ENFORCED", False)


@pytest.fixture(autouse=True)
def _module_gate_open(request, monkeypatch):
    """Part 34.1: the module gate (ModuleGateMiddleware) reads the company's switched-on modules with its OWN session,
    i.e. what the dev company really has on (Helpdesk / Performance are off there), never what a test sets up. A
    test of a module's API therefore sees the gate open; tests of the gate itself are marked `module_gate`."""
    if not request.node.get_closest_marker("module_gate"):
        from app.platform import modules

        monkeypatch.setattr(modules, "module_for_path", lambda path: None)


def pytest_configure(config):
    config.addinivalue_line("markers", "licence: Part 32 - the CTD licence rules apply (signed approvals, the lock)")
    config.addinivalue_line("markers", "fake_smtp: the test replaces smtplib with a fake, so it may turn the mail capture off")
    config.addinivalue_line("markers", "signup_closed: public sign-up as in production (closed)")
    config.addinivalue_line("markers", "module_gate: the module gate is live (tests of the gate itself)")
    config.addinivalue_line("markers", "company_settings: the test sees the dev company's own settings (no factory reset)")


@pytest.fixture(autouse=True)
def _signup_for_test_helpers(request, monkeypatch):
    """L3 (Part 27): public sign-up is closed in the app; many tests create users through /auth/register, so it is
    open for them. Tests marked signup_closed see the real default."""
    monkeypatch.setattr(settings, "PUBLIC_SIGNUP_ENABLED", not request.node.get_closest_marker("signup_closed"))


@pytest.fixture(autouse=True)
def _mail_capture_only(request, monkeypatch):
    """No test ever sends a real email: every send goes to the local capture (mailpit, 127.0.0.1:1025), whatever
    backend/.env says. Only tests marked fake_smtp (smtplib itself is replaced by a fake) turn the capture off."""
    capture = "" if request.node.get_closest_marker("fake_smtp") else "127.0.0.1:1025"
    monkeypatch.setattr(settings, "DEV_MAIL_CAPTURE", capture)


@pytest.fixture(autouse=True)
def _clear_settings_cache():
    """platform/settings/resolver.py's in-process cache (see its own module docstring --
    no Redis instance provisioned) is a process-level global, so a value written by one
    test's db_session (rolled back at that test's own teardown, never really persisted)
    would otherwise leak into every later test that reads the same key. Global/autouse
    rather than something only test_settings_resolver.py itself worries about -- ANY test
    that happens to call SettingsService.set() (directly, or indirectly through
    application code) can pollute it for every other test file too."""
    from app.platform.settings.resolver import clear_all_cache

    clear_all_cache()
    yield
    clear_all_cache()


@pytest.fixture()
def db_session(_default_tenant_context, request):
    # app.core.database's own SessionLocal "after_begin" event (see its comment) applies
    # `SET LOCAL app.tenant_id` from _default_tenant_context automatically the moment this
    # session's first statement opens its transaction -- nothing extra needed here.
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    if not request.node.get_closest_marker("company_settings"):
        _factory_settings(session)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


def _factory_settings(session) -> None:
    """Part 34.1: the suite runs on the dev company (tenant #1), whose admins change its settings (auto-shortlisting on,
    its own thresholds and scoring rules, Autopilot, interview busy-check...). Tests are written for a company on the
    built-in defaults, so inside this test's own transaction (rolled back afterwards - nothing is really deleted) the
    company-level setting overrides and company-wide scoring rules are set aside. Per-user settings stay. A test that
    needs the company's real configuration is marked `company_settings`."""
    from sqlalchemy import text

    tid = {"t": str(TENANT_1_ID)}
    session.execute(text("DELETE FROM setting_values WHERE tenant_id = :t AND scope_type = 'tenant'"), tid)
    session.execute(text("DELETE FROM scoring_rule_sets WHERE tenant_id = :t AND job_role_id IS NULL"), tid)
    session.flush()


control_plane_engine = create_engine(settings.APP_CONTROL_PLANE_DATABASE_URL)
ControlPlaneTestingSessionLocal = sessionmaker(bind=control_plane_engine)


@pytest.fixture()
def control_plane_db_session():
    """Same rolled-back-transaction isolation as db_session, but against the control-plane
    database -- for tests that create/mutate Tenant/TenantDomain rows without permanently
    touching this repo's own dev control plane (which already has a real, permanent tenant
    #1 row from hrctl.tenant bootstrap-existing -- see _default_tenant_context)."""
    connection = control_plane_engine.connect()
    transaction = connection.begin()
    session = ControlPlaneTestingSessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


def _create_user(db_session, role="admin", email=None) -> User:
    user = User(
        email=email or f"test-{uuid.uuid4().hex[:8]}@example.com",
        hashed_password=hash_password("testpassword123"),
        full_name="Test User",
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    # Part 5A: bridge_single_user is normally called from the two real user-creation
    # endpoints (auth/router.py's register(), users/router.py's create_user()) -- this
    # helper builds users directly via the ORM instead, so it needs the same call, or
    # every test using `client`/`make_auth_headers` would get a flat `role` the OLD
    # require_roles() honors but the NEW authz.require() resolves to zero permissions for.
    from app.platform.iam.roles import bridge_single_user

    bridge_single_user(db_session, TenantContext(tenant_id=TENANT_1_ID, slug="tenant1-test", isolation="dedicated_db"), user)
    return user


@pytest.fixture()
def make_auth_headers(db_session):
    """Create a user with the given role and return an Authorization header for them."""

    def _make(role="admin", email=None):
        user = _create_user(db_session, role=role, email=email)
        token = create_access_token(subject=str(user.id))
        return {"Authorization": f"Bearer {token}"}

    return _make


@pytest.fixture()
def anonymous_client(db_session):
    """A TestClient with no Authorization header, for auth/rejection tests."""

    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def client(db_session):
    # Defaults to an authenticated admin session so existing business-logic
    # tests (written before auth existed) don't need to manage tokens
    # themselves -- admin passes every role check. Auth-specific rejection
    # tests use `anonymous_client` / `make_auth_headers` instead.
    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        admin = _create_user(db_session, role="admin", email="test-admin@example.com")
        token = create_access_token(subject=str(admin.id))
        test_client.headers["Authorization"] = f"Bearer {token}"
        yield test_client
    app.dependency_overrides.clear()
