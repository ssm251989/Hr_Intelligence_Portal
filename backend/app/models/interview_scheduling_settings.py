from sqlalchemy import UniqueConstraint, Column, DateTime, Integer, Text, text

from app.core.database import Base
from app.platform.tenancy.mixins import TenantOwned


class InterviewSchedulingSettings(Base, TenantOwned):
    """One row per company (Part 37.1; was one per installation, id=1) holding the Interview Scheduling automation's
    configurable Excel tracker path -- an absolute path on the server machine to a
    workbook with an "Interviewer Pool" sheet and an "Interview Log" sheet (see
    app/interview_scheduling/tracker.py), set once via the Settings page. Null until a
    recruiter sets it; app/interview_scheduling/service.py has nothing to do until then.

    Same singleton-row pattern as LocalImportSettings/ScreeningSettings -- one small,
    rarely-changed config row, not worth its own multi-row table.
    """

    __tablename__ = "interview_scheduling_settings"
    # Part 37.1: one row per company (was one per installation, id = 1)
    __table_args__ = (UniqueConstraint("tenant_id", name="uq_interview_scheduling_settings_tenant"),)

    id = Column(Integer, primary_key=True)
    tracker_path = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=text("now()"))
