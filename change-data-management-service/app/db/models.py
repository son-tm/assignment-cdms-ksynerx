from datetime import datetime
from sqlalchemy import BigInteger, DateTime, Index, Integer, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class DataChangeLogModel(Base):
    __tablename__ = "data_change_logs"

    # identity
    change_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source_service: Mapped[str] = mapped_column(String(50), nullable=False)
    source_event_id: Mapped[str] = mapped_column(String(100), nullable=False)

    # change context
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(100), nullable=False)
    operation: Mapped[str] = mapped_column(String(20), nullable=False)
    changed_fields: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
    delta_payload: Mapped[dict] = mapped_column(JSONB, nullable=False)

    # time
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "source_service",
            "source_event_id",
            name="uq_data_change_logs_source_event",
        ),
        Index(
            "ix_data_change_logs_entity_history",
            "entity_type",
            "entity_id",
            "occurred_at",
        ),
    )

class StatisticModel(Base):
    __tablename__ = "statistic"

    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    total_received: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    total_inserted: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    total_duplicated: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )