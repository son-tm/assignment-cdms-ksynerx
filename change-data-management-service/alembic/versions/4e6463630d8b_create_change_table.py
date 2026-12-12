"""create change table

Revision ID: 4e6463630d8b
Revises: 
Create Date: 2026-12-12 15:50:16.151201

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '4e6463630d8b'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "data_change_logs",

        # Identity
        sa.Column(
            "change_id",
            sa.BigInteger(),
            primary_key=True,
            autoincrement=True,
            nullable=False,
        ),
        sa.Column("source_service", sa.String(50), nullable=False),
        sa.Column("source_event_id", sa.String(100), nullable=False),

        sa.Column("entity_type", sa.String(50), nullable=False),
        sa.Column("entity_id", sa.String(100), nullable=False),
        sa.Column("operation", sa.String(20), nullable=False),
        sa.Column("changed_fields", postgresql.JSONB(), nullable=False),
        sa.Column("delta_payload", postgresql.JSONB(), nullable=False),

        sa.Column("occurred_at",sa.DateTime(timezone=True),nullable=False),
        sa.Column(
            "recorded_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),


        sa.UniqueConstraint(
            "source_service",
            "source_event_id",
            name="uq_data_change_logs_source_event",
        ),
    )

    op.create_index(
        "ix_data_change_logs_entity_history",
        "data_change_logs",
        ["entity_type", "entity_id", "occurred_at"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        "ix_data_change_logs_entity_history",
        table_name="data_change_logs",
    )

    op.drop_table("data_change_logs")

