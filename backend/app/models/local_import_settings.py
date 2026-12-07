from sqlalchemy import UniqueConstraint, Column, DateTime, Integer, Text, text

from app.core.database import Base
from app.platform.tenancy.mixins import TenantOwned


class LocalImportSettings(Base, TenantOwned):
    """One row per company (Part 37.1; was one per installation, id=1) holding Part G's configurable ready-to-upload/already-
    uploaded root paths -- absolute paths on the server machine, set once via the "Import
    from Source" wizard's Local Import configure step (see app/local_import/router.py).
    Both start null (unconfigured) until a recruiter sets them; the scheduled scan
    (app/local_import/service.py) no-ops with nothing to do until they're set.

    Deliberately its own table, not folded into screening_settings -- that table is scoped
    to screening score thresholds, a completely unrelated concern from where local-import's
    folders live on disk.
    """

    __tablename__ = "local_import_settings"
    # Part 37.1: one row per company (was one per installation, id = 1)
    __table_args__ = (UniqueConstraint("tenant_id", name="uq_local_import_settings_tenant"),)

    id = Column(Integer, primary_key=True)
    ready_to_upload_root = Column(Text, nullable=True)
    already_uploaded_root = Column(Text, nullable=True)
    # How often the scheduled scan runs (app/local_import/scheduler.py). Unlike the two
    # paths above, this always has a value -- defaults to 30 (the original hardcoded
    # interval) so existing installs keep their current behavior after this column's
    # migration backfills it.
    scan_interval_minutes = Column(Integer, nullable=False, server_default=text("30"))
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
