"""Part 37.1: settings tables that hold ONE row per company (interview scheduling settings, the HR mailbox, local
import). They used to hold one row per installation (id = 1); now each company has its own row (unique tenant_id,
RLS), made the first time it is needed."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.platform.tenancy.context import require_current_tenant


def company_row(db: Session, model):
    """The current company's row of `model`, created (empty, committed) if the company has none yet. Never another
    company's row: the query is by the current company and RLS hides every other row anyway."""
    tenant_id = require_current_tenant().tenant_id
    row = db.query(model).filter(model.tenant_id == tenant_id).first()
    if row is not None:
        return row
    try:
        with db.begin_nested():
            row = model(tenant_id=tenant_id)
            db.add(row)
        db.commit()
    except IntegrityError:  # another request made it at the same moment
        db.rollback()
        row = db.query(model).filter(model.tenant_id == tenant_id).one()
    db.refresh(row)
    return row
