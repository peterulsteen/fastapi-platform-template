"""add updated_at to widgets

Revision ID: 9afd3e74b256
Revises: 2906c9d971a5
Create Date: 2026-03-04 14:10:12.888512

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "9afd3e74b256"
down_revision: str | Sequence[str] | None = "2906c9d971a5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "widgets",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("widgets", "updated_at")
