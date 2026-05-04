"""Add role column to user, drop is_superuser

Revision ID: a1b2c3d4e5f6
Revises: fe56fa70289e
Create Date: 2026-05-04 22:30:00.000000

Stores role as VARCHAR(20) rather than a Postgres native enum. See
docs/adr/002-string-column-not-postgres-enum.md for the rationale.
"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "a1b2c3d4e5f6"
down_revision = "fe56fa70289e"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "user",
        sa.Column(
            "role",
            sa.String(length=20),
            nullable=False,
            server_default="member",
        ),
    )
    op.execute("UPDATE \"user\" SET role = 'admin' WHERE is_superuser = true")
    op.drop_column("user", "is_superuser")


def downgrade() -> None:
    op.add_column(
        "user",
        sa.Column(
            "is_superuser",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )
    op.execute("UPDATE \"user\" SET is_superuser = true WHERE role = 'admin'")
    op.drop_column("user", "role")
