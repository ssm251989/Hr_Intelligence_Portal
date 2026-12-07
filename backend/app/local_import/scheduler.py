"""Part G: the scheduled trigger for run_local_import_scan, interval configurable via
local_import_settings.scan_interval_minutes (defaults to 30, the original hardcoded value).

Also hosts the shared HR mailbox's IMAP poll (app/integrations/imap_poll.py) -- reuses this
exact same BackgroundScheduler instance as a second registered job, fixed at 30 minutes and
not admin-configurable (unlike the scan above), rather than building a second scheduler.

APScheduler's BackgroundScheduler (thread-based) rather than AsyncIOScheduler -- everything
these jobs touch (the SQLAlchemy session, the synchronous Anthropic client, plain blocking
smtplib/imaplib calls) is sync code, so a background thread is the natural fit; there's no
async event loop involved anywhere here. Wired into app/main.py's lifespan (start on
startup, shut down on shutdown) -- this app's first background job, so also its first-ever
scheduler.
"""

import logging

from apscheduler.schedulers.background import BackgroundScheduler
from app.core.config import settings
from apscheduler.triggers.interval import IntervalTrigger

from app.core.database import SessionLocal
from app.local_import.service import run_local_import_scan
from app.platform.tenancy.context import tenant_context

logger = logging.getLogger(__name__)

JOB_ID = "local_import_scan"
DEFAULT_INTERVAL_MINUTES = 30
SCAN_TICK_MINUTES = 1

HR_INBOX_POLL_JOB_ID = "hr_inbox_poll"
HR_INBOX_POLL_INTERVAL_MINUTES = 30

_scheduler: BackgroundScheduler | None = None


def _active_companies() -> list[tuple]:
    """Part 37.2: every scheduled tick runs for every active company, each in its own database (dedicated_db) or under
    its own RLS scope (shared_rls) -- not only for tenant #1."""
    from app.platform.tenancy.database_cp import ControlPlaneSessionLocal
    from app.platform.tenancy.models_cp import Tenant

    cp = ControlPlaneSessionLocal()
    try:
        return [(t.id, t.slug, t.isolation) for t in cp.query(Tenant).filter(Tenant.status == "active").order_by(Tenant.created_at).all()]
    finally:
        cp.close()


# Part 37.1: each company has its own scan interval (local_import_settings.scan_interval_minutes). The job ticks
# every minute and scans a company once its interval has passed since its last scan (or since this process started).
_last_scan: dict = {}


def _scan_due(tenant_id, interval_minutes: int, now: float) -> bool:
    last = _last_scan.setdefault(tenant_id, now)
    if now - last < interval_minutes * 60 - 5:
        return False
    _last_scan[tenant_id] = now
    return True


def _run_scheduled_scan() -> None:
    import time

    from app.models.local_import_settings import LocalImportSettings

    now = time.monotonic()
    for tenant_id, slug, isolation in _active_companies():
        # One company's bad run (e.g. a transient Anthropic outage) never stops the others or the scheduler thread.
        try:
            with tenant_context(tenant_id, slug, isolation):
                db = SessionLocal()
                try:
                    row = db.query(LocalImportSettings).filter(LocalImportSettings.tenant_id == tenant_id).first()
                    configured = row is not None and row.ready_to_upload_root and row.already_uploaded_root
                    interval = (row.scan_interval_minutes if row is not None else None) or DEFAULT_INTERVAL_MINUTES
                finally:
                    db.close()
                if configured and _scan_due(tenant_id, interval, now):
                    run_local_import_scan()
        except Exception:
            logger.exception("Local import scheduled scan failed for %s", slug)


def _run_scheduled_hr_inbox_poll() -> None:
    # Local imports -- avoids a module-level import cycle risk between this module and
    # app.integrations.imap_poll/hr_email.
    from app.integrations.imap_poll import ImapError, is_imap_configured, poll_hr_inbox
    from app.models.hr_integration import HrIntegration

    # Part 37.1: every active company polls its OWN HR mailbox (one hr_integrations row per company). A company
    # without a mailbox row has nothing to poll -- the tick never creates one.
    for tenant_id, slug, isolation in _active_companies():
        with tenant_context(tenant_id, slug, isolation):
            db = SessionLocal()
            try:
                hr_integration = db.query(HrIntegration).filter(HrIntegration.tenant_id == tenant_id).first()
                if hr_integration is None or not is_imap_configured(hr_integration):
                    continue
                poll_hr_inbox(db, hr_integration)
            except ImapError:
                # A bad tick (mailbox unreachable, credentials revoked, ...) never crashes the scheduler thread.
                logger.exception("HR inbox IMAP poll failed for %s", slug)
            except Exception:
                logger.exception("HR inbox IMAP poll failed for %s", slug)
            finally:
                db.close()  # rolls back whatever the failed tick left open


def _run_interview_automation() -> None:
    try:
        from app.interview_scheduling.automation import run_all_tenants

        from app.platform.jobs.inapp import record

        result = run_all_tenants("in_app")
        record("interview_automation", 60, ok=True, result=result)
        if any(isinstance(v, dict) and (v.get("released") or v.get("retried")) for v in result.values()):
            logger.info("interview automation: %s", result)
    except Exception as exc:  # noqa: BLE001
        logger.exception("interview automation failed")
        from app.platform.jobs.inapp import record

        record("interview_automation", 60, ok=False, error=str(exc))


def _run_activation_sweep() -> None:
    try:
        from app.platform.activation import sweep

        from app.platform.jobs.inapp import record

        result = sweep()
        record("activation_sweep", 60, ok=True, result=result)
        if any(v for k, v in result.items() if k != "skipped"):
            logger.info("activation sweep: %s", result)
    except Exception as exc:  # noqa: BLE001
        logger.exception("activation sweep failed")
        from app.platform.jobs.inapp import record

        record("activation_sweep", 60, ok=False, error=str(exc))


def _close_idle_company_pools() -> None:
    try:
        from app.platform.tenancy.engines import registry

        closed = registry.close_idle()
        if closed:
            logger.info("closed idle database pools of %d companies", len(closed))
    except Exception:  # noqa: BLE001
        logger.exception("closing idle company database pools failed")


def start_scheduler() -> BackgroundScheduler:
    global _scheduler
    scheduler = BackgroundScheduler()
    # Part 37.1: ticks every minute; each company is scanned on its own interval (see _scan_due)
    scheduler.add_job(_run_scheduled_scan, trigger=IntervalTrigger(minutes=SCAN_TICK_MINUTES), id=JOB_ID)
    scheduler.add_job(
        _run_scheduled_hr_inbox_poll,
        trigger=IntervalTrigger(minutes=HR_INBOX_POLL_INTERVAL_MINUTES),
        id=HR_INBOX_POLL_JOB_ID,
    )
    # Part 37.2: close the connection pools of dedicated-database companies nobody used for a while
    scheduler.add_job(_close_idle_company_pools, trigger=IntervalTrigger(minutes=5), id="tenant_db_idle_close")
    # Part 19.2b/c: activation emails -- retries with backoff + escalation by priority (one process at a time)
    scheduler.add_job(_run_activation_sweep, trigger=IntervalTrigger(minutes=1), id="activation_sweep")
    # fix 2026-10-04: interview scheduling after the auto-shortlist undo window + mailbox retries.
    # Here (not only in Celery beat) because no Celery worker runs in dev / single installs.
    if settings.INTERVIEW_JOBS_IN_APP:
        scheduler.add_job(_run_interview_automation, trigger=IntervalTrigger(minutes=1), id="interview_automation")
    if settings.JOBS_IN_APP:  # every other scheduled job (reminders, salary-form reminder, timers ...) -- see platform/jobs/inapp.py
        from app.platform.jobs.inapp import schedule_all

        logger.info("background jobs running inside the backend: %s", ", ".join(schedule_all(scheduler)))
    scheduler.start()
    _scheduler = scheduler
    return scheduler


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None


def reschedule_scan_interval(minutes: int) -> None:
    """Called right after a settings save (app/local_import/router.py). Part 37.1: the scan job ticks every minute and
    reads each company's own interval on every tick, so a changed interval takes effect without a restart and without
    touching the job (other companies keep theirs). Kept so callers need not change; nothing to do."""
    return None
