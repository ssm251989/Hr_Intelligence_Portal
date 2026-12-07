"""Part 37.2: a database per company. Two REAL dedicated-database companies are made on the local PostgreSQL for this
module (provisioning.create_tenant: CREATE DATABASE + migrations + defaults) and dropped again at the end, beside
tenant #1 and the shared sandbox in the installation database.

- the app picks each company's database from its TenantContext (host <slug>.localhost in multi mode);
- each company signs in and sees only its own data; a cross-company read is impossible (tokens, API keys, headers,
  raw SQL);
- one small, reused connection pool per company, closed when idle, capped in number;
- migrations and the scheduled jobs reach every company in its own database.
"""

import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.candidate import Candidate
from app.models.user import User
from app.platform.tenancy import provisioning
from app.platform.tenancy.context import TENANT_1_ID, TenantContext, tenant_context
from app.platform.tenancy.database_cp import ControlPlaneSessionLocal
from app.platform.tenancy.engines import TenantEngineRegistry, engine_for_current, registry
from app.platform.tenancy.middleware import clear_single_tenant_cache, slug_from_host
from app.platform.tenancy.models_cp import ControlPlaneSecret, Tenant, TenantProvisioningJob


def _drop(slug: str) -> None:
    cp = ControlPlaneSessionLocal()
    try:
        tenant = cp.query(Tenant).filter(Tenant.slug == slug).first()
        tid = tenant.id if tenant else None
    finally:
        cp.close()
    if tid is None:
        return
    provisioning.delete_tenant(slug, confirm=slug, drop_database=True)
    cp = ControlPlaneSessionLocal()
    try:
        cp.query(TenantProvisioningJob).filter(TenantProvisioningJob.tenant_id == tid).delete(synchronize_session=False)
        cp.query(ControlPlaneSecret).filter(ControlPlaneSecret.ref.in_([f"tenant-{tid}-db-dsn", f"tenant-{tid}-admin-dsn"])).delete(synchronize_session=False)
        cp.query(Tenant).filter(Tenant.id == tid).delete(synchronize_session=False)
        cp.commit()
    finally:
        cp.close()


@pytest.fixture(scope="module")
def companies():
    """{"a": ctx, "b": ctx} -- two dedicated-database companies, each with an admin and one candidate of its own."""
    tag = uuid.uuid4().hex[:6]
    made = {}
    try:
        for key in ("a", "b"):
            slug = f"t37{key}-{tag}"
            out = provisioning.create_tenant(slug=slug, name=f"Company {key.upper()} {tag}", isolation="dedicated_db", notify=lambda _m: None)
            ctx = TenantContext(tenant_id=uuid.UUID(out["tenant_id"]), slug=slug, isolation="dedicated_db")
            made[key] = ctx
            with tenant_context(ctx.tenant_id, slug, "dedicated_db"):
                db = SessionLocal()
                try:
                    from app.platform.iam.roles import bridge_single_user

                    user = User(email=f"admin@{slug}.example", hashed_password=hash_password("Pass 12345"), full_name=f"Admin {key}", role="admin")
                    db.add(user)
                    db.add(Candidate(full_name=f"Only In {key.upper()} {tag}", email=f"cand@{slug}.example"))
                    db.commit()
                    bridge_single_user(db, ctx, user)
                    from app.platform import module_status

                    module_status.activate(db, ctx, ["jobs", "candidates"], actor="test")  # as after CTD's approval
                    db.commit()
                    made[key + "_user"] = user.id
                finally:
                    db.close()
        yield made
    finally:
        for key in ("a", "b"):
            if key in made:
                _drop(made[key].slug)


@pytest.fixture()
def multi(monkeypatch):
    monkeypatch.setattr(settings, "TENANCY_MODE", "multi")
    clear_single_tenant_cache()
    yield TestClient(app)  # no lifespan: no scheduler in this test; no get_db override: the real routing
    clear_single_tenant_cache()


def _db_name(ctx) -> str:
    with tenant_context(ctx.tenant_id, ctx.slug, ctx.isolation):
        db = SessionLocal()
        try:
            return db.execute(text("select current_database()")).scalar()
        finally:
            db.close()


def _token(companies, key) -> dict:
    return {"Authorization": f"Bearer {create_access_token(subject=str(companies[key + '_user']), extra_claims={'tid': str(companies[key].tenant_id)})}"}


# ---- the right database ----


def test_each_company_is_served_from_its_own_database(companies):
    a, b = companies["a"], companies["b"]
    assert _db_name(a) == f"hrms_t_{a.slug.replace('-', '_')}"
    assert _db_name(b) == f"hrms_t_{b.slug.replace('-', '_')}"
    shared = TenantContext(tenant_id=uuid.uuid4(), slug="shared", isolation="shared_rls")
    tenant_1 = TenantContext(tenant_id=TENANT_1_ID, slug="ctd-techs", isolation="dedicated_db")
    installation = settings.APP_DATABASE_URL.rsplit("/", 1)[1].split("?")[0]
    assert _db_name(shared) == _db_name(tenant_1) == installation


def test_host_name_picks_the_company():
    assert slug_from_host("acme.localhost") == "acme"
    assert slug_from_host("localhost") is None
    assert slug_from_host("a.b.localhost") is None
    assert slug_from_host("acme.example.com") is None


def test_each_company_signs_in_and_sees_only_its_own_data(companies, multi):
    for me, other in (("a", "b"), ("b", "a")):
        host = {"Host": f"{companies[me].slug}.localhost"}
        r = multi.get("/auth/me", headers={**host, **_token(companies, me)})
        assert r.status_code == 200, r.text
        assert r.json()["email"] == f"admin@{companies[me].slug}.example"
        r = multi.get("/candidates", headers={**host, **_token(companies, me)})
        assert r.status_code == 200, r.text
        body = r.json()
        names = {c["full_name"] for c in (body if isinstance(body, list) else body.get("items", []))}
        assert any(n.startswith(f"Only In {me.upper()}") for n in names)
        assert not any(n.startswith(f"Only In {other.upper()}") for n in names)
        assert not any("@" in n for n in names)


def test_a_token_of_one_company_never_opens_another(companies, multi):
    r = multi.get("/auth/me", headers={"Host": f"{companies['b'].slug}.localhost", **_token(companies, "a")})
    assert r.status_code in (401, 403)
    # a token WITHOUT the company claim: A's user id does not exist in B's database
    bare = {"Authorization": f"Bearer {create_access_token(subject=str(companies['a_user']))}"}
    assert multi.get("/auth/me", headers={"Host": f"{companies['b'].slug}.localhost", **bare}).status_code == 401
    # the host wins over an X-Tenant-Slug header pointing at the other company
    r = multi.get("/auth/me", headers={"Host": f"{companies['a'].slug}.localhost", "X-Tenant-Slug": companies["b"].slug, **_token(companies, "a")})
    assert r.status_code == 200 and r.json()["email"].endswith(f"{companies['a'].slug}.example")


def test_an_api_key_of_one_company_never_works_in_another(companies, multi):
    from app.public_api import keys as key_service

    a = companies["a"]
    with tenant_context(a.tenant_id, a.slug, a.isolation):
        db = SessionLocal()
        try:
            _row, full = key_service.create_key(db, a, db.get(User, companies["a_user"]), name="ATS", scopes=["candidates"])
            db.commit()
        finally:
            db.close()
    auth = {"Authorization": f"Bearer {full}"}
    assert multi.get("/api/public/v1/jobs", headers={"Host": f"{a.slug}.localhost", **auth}).status_code != 401  # accepted at home
    r = multi.get("/api/public/v1/jobs", headers={"Host": f"{companies['b'].slug}.localhost", **auth})
    assert r.status_code == 401


def test_raw_sql_cannot_read_across_companies(companies):
    a, b = companies["a"], companies["b"]
    with tenant_context(b.tenant_id, b.slug, b.isolation):
        db = SessionLocal()
        try:
            # B's database holds no row of A, whatever the query asks for
            assert db.execute(text("select count(*) from candidates where full_name like 'Only In A%'")).scalar() == 0
            assert db.execute(text("select count(*) from users where email like :e"), {"e": f"%{a.slug}%"}).scalar() == 0
        finally:
            db.close()
    # and inside A's own database, RLS still applies: a session set to another company sees nothing there
    engine = registry.get_engine(a)
    with engine.connect() as conn:
        conn.execute(text("select set_config('app.tenant_id', :t, false)"), {"t": str(b.tenant_id)})
        assert conn.execute(text("select count(*) from candidates")).scalar() == 0
        conn.execute(text("select set_config('app.tenant_id', '', false)"))
        conn.rollback()
    # the installation database (ctd-techs, sandbox) has none of them either
    with tenant_context(TENANT_1_ID, "ctd-techs", "dedicated_db"):
        db = SessionLocal()
        try:
            assert db.execute(text("select count(*) from candidates where full_name like 'Only In %'")).scalar() == 0
        finally:
            db.close()


def test_a_company_being_set_up_is_not_served(companies, multi):
    cp = ControlPlaneSessionLocal()
    try:
        cp.get(Tenant, companies["b"].tenant_id).status = "provisioning"
        cp.commit()
        assert multi.get("/auth/me", headers={"Host": f"{companies['b'].slug}.localhost", **_token(companies, "b")}).status_code == 503
    finally:
        cp.get(Tenant, companies["b"].tenant_id).status = "active"
        cp.commit()
        cp.close()


# ---- pools ----


def test_one_pool_per_company_reused_and_closed_when_idle(companies):
    a = companies["a"]
    first = registry.get_engine(a)
    with tenant_context(a.tenant_id, a.slug, a.isolation):
        assert engine_for_current() is first  # reused, never a new engine per session
    for _ in range(20):
        _db_name(a)
    stats = registry.stats()[str(a.tenant_id)]
    assert stats["checked_out"] == 0 and stats["size"] == settings.TENANT_DB_POOL_SIZE
    assert str(a.tenant_id) in registry.close_idle(max_idle_seconds=0)
    assert a.tenant_id not in registry.cached_tenant_ids()
    assert _db_name(a).startswith("hrms_t_")  # reopens on next use


def test_the_number_of_pools_is_capped(companies):
    small = TenantEngineRegistry(max_cached_engines=1)
    ea = small.get_engine(companies["a"])
    small.get_engine(companies["b"])
    assert small.cached_tenant_ids() == [companies["b"].tenant_id]
    assert ea.pool.checkedin() == 0  # the evicted company's pool was closed
    small.close_idle(max_idle_seconds=0)


# ---- migrations + jobs reach every company ----


def test_migrations_target_every_company_database(companies):
    targets = provisioning.migration_targets()
    for key in ("a", "b"):
        dsn = [d for d, slugs in targets.items() if companies[key].slug in slugs]
        assert len(dsn) == 1 and dsn[0].endswith(f"/hrms_t_{companies[key].slug.replace('-', '_')}")
    assert "ctd-techs" in targets[settings.DATABASE_URL]


def test_scheduled_jobs_run_for_every_company_in_its_own_database(companies, monkeypatch):
    from app.platform.jobs import inapp, scheduled

    seen = {}

    def probe(db, tenant):
        seen[tenant.slug] = db.execute(text("select current_database()")).scalar()
        return "ok"

    monkeypatch.setitem(scheduled.JOBS, "probe_37", probe)
    monkeypatch.setattr(inapp, "record", lambda *a, **k: None)
    inapp.run_job("probe_37", 60)
    for key in ("a", "b"):
        assert seen[companies[key].slug] == f"hrms_t_{companies[key].slug.replace('-', '_')}"
    assert seen["ctd-techs"] == settings.APP_DATABASE_URL.rsplit("/", 1)[1].split("?")[0]
