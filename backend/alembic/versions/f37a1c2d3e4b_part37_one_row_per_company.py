"""part 37.1: interview scheduling settings, the HR mailbox and local import - one row per company

The three tables held one row per installation (id = 1). They already carry tenant_id + RLS, so a second company on
the same database could not see that row and "create it if missing" hit the primary key. Now: one row per company
(unique tenant_id), the id comes from the table's own sequence, and the existing row stays with ctd-techs (tenant #1).

Revision ID: f37a1c2d3e4b
Revises: f30c3d5e7a92
Create Date: 2026-12-07 13:30:00

"""
from typing import Sequence, Union

from alembic import op

revision: str = 'f37a1c2d3e4b'
down_revision: Union[str, Sequence[str], None] = 'f30c3d5e7a92'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLES = ("interview_scheduling_settings", "hr_integrations", "local_import_settings")
TENANT_1 = "00000000-0000-0000-0000-000000000001"


def upgrade() -> None:
    for table in TABLES:
        # The single row belongs to ctd-techs (tenant #1). It already does wherever Part 2 ran; this makes it explicit.
        op.execute(f"UPDATE {table} SET tenant_id = '{TENANT_1}' WHERE id = 1 AND tenant_id IS NULL")
        # More than one row of one company (cannot happen through the app) -> keep the lowest id.
        op.execute(f"DELETE FROM {table} a USING {table} b WHERE a.tenant_id = b.tenant_id AND a.id > b.id")
        op.create_unique_constraint(f"uq_{table}_tenant", table, ["tenant_id"])
        # The rows were made with an explicit id = 1, so the sequence never moved: the next company must not get id 1.
        op.execute(f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), GREATEST((SELECT COALESCE(MAX(id), 0) FROM {table}), 1))")


def downgrade() -> None:
    for table in TABLES:
        op.drop_constraint(f"uq_{table}_tenant", table, type_="unique")
        op.execute(f"DELETE FROM {table} WHERE tenant_id <> '{TENANT_1}'")
        op.execute(f"UPDATE {table} SET id = 1")
