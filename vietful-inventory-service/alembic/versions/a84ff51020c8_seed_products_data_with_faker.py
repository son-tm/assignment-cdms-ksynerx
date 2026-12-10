"""seed products data with faker

Revision ID: a84ff51020c8
Revises: 498332584f2e
Create Date: 2026-12-10 15:28:12.611369

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from faker import Faker


# revision identifiers, used by Alembic.
revision: str = 'a84ff51020c8'
down_revision: Union[str, Sequence[str], None] = '498332584f2e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


SEED_COUNT = 20

products_table = sa.table(
    "products",
    sa.column("product_name", sa.String),
    sa.column("sku", sa.String),
    sa.column("outbound_type", sa.String),
    sa.column("num_days_export_before_exp_date", sa.Integer),
    sa.column("packing_note", sa.Text),
    sa.column("avatar_url", sa.String),
    sa.column("is_physical", sa.Boolean),
    sa.column("partner_sku", sa.String),
    sa.column("color", sa.String),
    sa.column("size", sa.String),
    sa.column("description", sa.Text),
    sa.column("is_active", sa.Boolean),
    sa.column("units", sa.JSON),
    sa.column("country_of_origin", sa.String),
)


def _generate_rows(count: int = SEED_COUNT) -> list[dict]:
    fake = Faker("vi_VN")
    Faker.seed(42)
    fake.unique.clear()

    rows: list[dict] = []
    for i in range(count):
        rows.append(
            {
                "product_name": f"Sản phẩm {i + 1}",
                "sku": f"SKU-{fake.unique.bothify('######').upper()}",
                "outbound_type": fake.random_element(
                    ["NotDefined", "FIFO", "LIFO", "FEFO", "LEFO"]
                ),
                "num_days_export_before_exp_date": fake.random_int(min=7, max=45),
                "packing_note": fake.sentence(nb_words=6),
                "avatar_url": fake.image_url(),
                "is_physical": fake.boolean(chance_of_getting_true=85),
                "partner_sku": fake.bothify("PTN-####").upper(),
                "color": fake.color_name(),
                "size": fake.random_element(["S", "M", "L", "XL"]),
                "description": fake.paragraph(nb_sentences=2),
                "is_active": True,
                "units": [{"unitCode": "Pieces", "quantity": 1}],
                "country_of_origin": fake.country(),
            }
        )
    return rows


def upgrade() -> None:
    """Upgrade schema."""
    rows = _generate_rows(SEED_COUNT)
    if rows:
        op.bulk_insert(products_table, rows)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(products_table.delete())