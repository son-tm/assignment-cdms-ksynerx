"""create product table

Revision ID: 498332584f2e
Revises: 
Create Date: 2026-12-10 15:17:40.383124

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '498332584f2e'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "products",
        sa.Column("product_id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("product_name", sa.String(length=255), nullable=False),
        sa.Column("sku", sa.String(length=100), nullable=False),
        sa.Column("outbound_type", sa.String(length=50), nullable=True),
        sa.Column("num_days_export_before_exp_date", sa.Integer(), nullable=True),
        sa.Column("packing_note", sa.Text(), nullable=True),
        sa.Column("avatar_url", sa.String(length=500), nullable=True),
        sa.Column("is_physical", sa.Boolean(), nullable=False),
        sa.Column("partner_sku", sa.String(length=100), nullable=True),
        sa.Column("color", sa.String(length=50), nullable=True),
        sa.Column("size", sa.String(length=50), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("units", sa.JSON(), nullable=True),
        sa.Column("country_of_origin", sa.String(length=100), nullable=True),
        sa.PrimaryKeyConstraint("product_id"),
    )
    op.create_index(op.f("ix_products_sku"), "products", ["sku"], unique=True)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_products_sku"), table_name="products")
    op.drop_table("products")