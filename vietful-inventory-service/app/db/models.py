from sqlalchemy import Boolean, Integer, JSON, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"

    product_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    sku: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    outbound_type: Mapped[str | None] = mapped_column(
        String(50), default="NotDefined", nullable=True
    )
    num_days_export_before_exp_date: Mapped[int | None] = mapped_column(Integer, nullable=True)
    packing_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_physical: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    partner_sku: Mapped[str | None] = mapped_column(String(100), nullable=True)
    color: Mapped[str | None] = mapped_column(String(50), nullable=True)
    size: Mapped[str | None] = mapped_column(String(50), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    units: Mapped[list[dict] | None] = mapped_column(JSON, nullable=True)
    country_of_origin: Mapped[str | None] = mapped_column(String(100), nullable=True)