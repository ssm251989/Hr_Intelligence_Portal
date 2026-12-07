"""Part 37.2: which database a company's data lives in, and one small connection pool per dedicated-database company.

- tenant #1 (ctd-techs) and every shared_rls company: the installation database (app.core.database.engine), separated
  by RLS;
- every other dedicated_db company: its own database. The DSN (runtime, RLS-subject role) comes from the control
  plane's SecretStore (`db_dsn_secret_ref`), never from a plaintext column or the code.

Each company gets its own SQLAlchemy engine with a small pool (TENANT_DB_POOL_SIZE + TENANT_DB_MAX_OVERFLOW), made
the first time the company is used. Engines not used for TENANT_DB_IDLE_CLOSE_SECONDS are closed (close_idle(), run
by the in-app scheduler every few minutes), and at most TENANT_DB_MAX_ENGINES are kept (least recently used closed
first), so connections never grow with the number of companies.

The ORM (app.core.database.SessionLocal) asks engine_for_current() on every new session, so a request, a Celery task
or a scheduler tick lands in the right database just by having its TenantContext set.
"""

import threading
import time
from collections import OrderedDict
from typing import Optional
from uuid import UUID

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from app.core.config import settings
from app.platform.tenancy.context import TENANT_1_ID, TenantContext, get_current_tenant

CONTROL_PLANE_SECRET_SCOPE = "control_plane"


class TenantDatabaseUnavailable(Exception):
    """A dedicated-database company whose database is not reachable yet (still provisioning, no DSN stored)."""


def uses_installation_db(ctx: Optional[TenantContext]) -> bool:
    return ctx is None or ctx.tenant_id == TENANT_1_ID or ctx.isolation != "dedicated_db"


class TenantEngineRegistry:
    def __init__(self, control_plane_db_factory=None, max_cached_engines: Optional[int] = None):
        """`control_plane_db_factory`: a zero-arg callable returning a control-plane Session (default
        ControlPlaneSessionLocal); each DSN lookup opens and closes its own short session."""
        self._control_plane_db_factory = control_plane_db_factory
        self._max = max_cached_engines or settings.TENANT_DB_MAX_ENGINES
        self._engines: "OrderedDict[UUID, Engine]" = OrderedDict()
        self._last_used: dict[UUID, float] = {}
        self._lock = threading.RLock()

    def _cp(self):
        if self._control_plane_db_factory is None:
            from app.platform.tenancy.database_cp import ControlPlaneSessionLocal

            return ControlPlaneSessionLocal()
        return self._control_plane_db_factory()

    def _resolve_dsn(self, tenant_id: UUID) -> str:
        from app.platform.secrets.store import get_secret_store
        from app.platform.tenancy.models_cp import ControlPlaneSecret, ControlPlaneSecretScope, Tenant

        db = self._cp()
        try:
            tenant = db.get(Tenant, tenant_id)
            if tenant is None or not tenant.db_dsn_secret_ref:
                raise TenantDatabaseUnavailable(f"company {tenant_id} has no database yet (still provisioning?)")
            store = get_secret_store(db, ControlPlaneSecret, ControlPlaneSecretScope, CONTROL_PLANE_SECRET_SCOPE)
            return store.get(tenant.db_dsn_secret_ref)
        finally:
            db.close()

    def get_engine(self, tenant) -> Engine:
        """`tenant`: a TenantContext or a control-plane Tenant row (both have id/tenant_id + isolation)."""
        tenant_id = getattr(tenant, "tenant_id", None) or tenant.id
        if tenant_id == TENANT_1_ID or tenant.isolation != "dedicated_db":
            from app.core.database import engine

            return engine
        with self._lock:
            cached = self._engines.get(tenant_id)
            if cached is not None:
                self._engines.move_to_end(tenant_id)
                self._last_used[tenant_id] = time.monotonic()
                return cached
            engine = create_engine(
                self._resolve_dsn(tenant_id), pool_size=settings.TENANT_DB_POOL_SIZE, max_overflow=settings.TENANT_DB_MAX_OVERFLOW,
                pool_pre_ping=True, pool_recycle=1800, pool_timeout=30,
            )
            self._engines[tenant_id] = engine
            self._last_used[tenant_id] = time.monotonic()
            while len(self._engines) > self._max:
                old_id, old = self._engines.popitem(last=False)
                self._last_used.pop(old_id, None)
                old.dispose()
            return engine

    def session_for(self, tenant):
        from app.core.database import SessionLocal

        return SessionLocal(bind=self.get_engine(tenant))

    def evict(self, tenant_id: UUID) -> None:
        with self._lock:
            engine = self._engines.pop(tenant_id, None)
            self._last_used.pop(tenant_id, None)
        if engine is not None:
            engine.dispose()

    def close_idle(self, max_idle_seconds: Optional[float] = None) -> list[str]:
        """Closes the pools of companies nobody used for a while; they reopen on next use."""
        limit = settings.TENANT_DB_IDLE_CLOSE_SECONDS if max_idle_seconds is None else max_idle_seconds
        now = time.monotonic()
        with self._lock:
            idle = [tid for tid, at in self._last_used.items() if now - at >= limit]
            engines = [(tid, self._engines.pop(tid)) for tid in idle if tid in self._engines]
            for tid in idle:
                self._last_used.pop(tid, None)
        for _tid, engine in engines:
            engine.dispose()
        return [str(tid) for tid, _ in engines]

    def stats(self) -> dict:
        """Per company: pool size, connections checked out / idle in the pool (for Health and the load check)."""
        with self._lock:
            items = list(self._engines.items())
        out = {}
        for tid, engine in items:
            pool = engine.pool
            out[str(tid)] = {"size": pool.size(), "checked_out": pool.checkedout(), "in_pool": pool.checkedin(),
                             "overflow": pool.overflow()}
        return out

    def cached_tenant_ids(self) -> list:
        with self._lock:
            return list(self._engines.keys())


registry = TenantEngineRegistry()


def engine_for_current() -> Engine:
    """The engine of the current TenantContext's database (the installation database without a context)."""
    ctx = get_current_tenant()
    if uses_installation_db(ctx):
        from app.core.database import engine

        return engine
    return registry.get_engine(ctx)
