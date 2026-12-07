from sqlalchemy.orm import Session

from app.models.interview_scheduling_settings import InterviewSchedulingSettings
from app.platform.tenancy.company_row import company_row


def get_interview_scheduling_settings(db: Session) -> InterviewSchedulingSettings:
    """The current company's settings row (Part 37.1: one per company), made the first time it is needed."""
    return company_row(db, InterviewSchedulingSettings)
