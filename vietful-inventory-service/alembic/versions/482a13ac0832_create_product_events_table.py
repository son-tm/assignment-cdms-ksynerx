"""create_product_events_table

Revision ID: 482a13ac0832
Revises: a84ff51020c8
Create Date: 2026-12-11 13:29:41.799427

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '482a13ac0832'
down_revision: Union[str, Sequence[str], None] = 'a84ff51020c8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "product_outbox_events",
        sa.Column("event_id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column(
            "aggregate_type",
            sa.String(length=50),
            server_default=sa.text("'product'"),
            nullable=False,
        ),
        sa.Column("aggregate_id", sa.BigInteger(), nullable=False),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "status",
            sa.String(length=20),
            server_default=sa.text("'PENDING'"),
            nullable=False,
        ),
        sa.Column(
            "retry_count",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("event_id"),
    )
    op.create_index(
        op.f("ix_product_outbox_events_aggregate_id"),
        "product_outbox_events",
        ["aggregate_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_product_outbox_events_status"),
        "product_outbox_events",
        ["status"],
        unique=False,
    )
    op.create_index(
        op.f("ix_product_outbox_events_created_at"),
        "product_outbox_events",
        ["created_at"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        op.f("ix_product_outbox_events_created_at"),
        table_name="product_outbox_events",
    )
    op.drop_index(
        op.f("ix_product_outbox_events_status"),
        table_name="product_outbox_events",
    )
    op.drop_index(
        op.f("ix_product_outbox_events_aggregate_id"),
        table_name="product_outbox_events",
    )
    op.drop_table("product_outbox_events")
