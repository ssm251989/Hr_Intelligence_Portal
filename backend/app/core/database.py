from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.orm import Session as OrmSession

from app.core.config import settings

engine = create_engine(settings.APP_DATABASE_URL)


class TenantRoutingSession(OrmSession):
    """Part 37.2: a session with no explicit bind opens its connection on the CURRENT company's database
    (platform.tenancy.engines: the installation database for tenant #1 and shared_rls companies, the company's own
    database for dedicated_db ones). The database is chosen once, the first time the session needs a connection, and
    kept for the session's life, so one session never mixes two companies' databases."""

    _routed_engine = None

    def get_bind(self, mapper=None, clause=None, **kw):
        if self.bind is not None:  # an explicit bind (tests, tools, registry.session_for) wins
            return super().get_bind(mapper=mapper, clause=clause, **kw)
        if self._routed_engine is None:
            from app.platform.tenancy.engines import engine_for_current

            self._routed_engine = engine_for_current()
        return self._routed_engine


SessionLocal = sessionmaker(class_=TenantRoutingSession, autocommit=False, autoflush=False)

Base = declarative_base()


@event.listens_for(OrmSession, "after_begin")
def _set_tenant_id_for_rls(session, transaction, connection) -> None:
    """Part 2 (docs/HRMS_COMPLETE_SPEC.txt): SET LOCAL app.tenant_id = <current
    TenantContext>, re-applied at the start of EVERY transaction ANY ORM Session opens (not
    just its first, and not just SessionLocal's own -- registered on the base Session class,
    same as platform.tenancy.mixins's read-filter event, so tests' own separately-
    constructed sessionmaker bound to the same engine gets this too) -- exactly the "per
    transaction" the spec calls for, and safe against connection-pool reuse leaking one
    tenant's setting into a later session's first transaction, unlike a plain (non-LOCAL)
    SET applied once at session creation would be. Fires for a raw SessionLocal() call
    outside of get_db() below too (app/local_import/scheduler.py's background job) -- as
    long as a TenantContext is active (contextvars, not a session attribute) when that
    transaction begins; see platform.tenancy.context.tenant_context for how the scheduler
    supplies one itself, since it has no request to inherit one from. A control-plane
    session's transaction harmlessly sets the same value too -- no tenant table there for
    any RLS policy to apply to.

    This is what actually makes every tenant table's RLS policy
    (`USING (tenant_id = current_setting('app.tenant_id', true)::uuid)`) apply -- the
    enforcement that covers raw/non-ORM SQL too, unlike TenantOwned's own app-layer read
    filter, which only ever sees ORM queries.
    """
    from app.platform.tenancy.context import get_current_tenant

    ctx = get_current_tenant()
    if ctx is not None:
        # set_config(..., true) == SET LOCAL, but takes a bound parameter with every driver
        # (psycopg 3 sends parameters server-side and PostgreSQL rejects `SET LOCAL x = $1`).
        connection.execute(text("SELECT set_config('app.tenant_id', :tid, true)"), {"tid": str(ctx.tenant_id)})


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
