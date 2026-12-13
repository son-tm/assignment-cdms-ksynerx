from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert
from typing import Dict, Any, List, Optional
from app.db.models import DataChangeLogModel, StatisticModel
from app.schemas import  DataChangeLogCreate
from datetime import datetime
class DbService:
    @classmethod
    async def get_change_log_list(
        cls,
        session: AsyncSession,
        entity_type: str | None = None ,
        entity_id: list[str] | None = None,
        from_date: datetime | None = None,
        to_date: datetime | None = None,
        page_index: int = 0,
        page_size: int = 10,
    ) -> Dict[str, Any]:
        conditions = []

        if entity_type:
            pattern = f"%{entity_type.strip()}%"
            conditions.append(
               DataChangeLogModel.entity_type.ilike(pattern),
            )

        if entity_id:
            conditions.append(DataChangeLogModel.entity_id.in_(entity_id))

        if from_date and to_date:
            conditions.append(DataChangeLogModel.occurred_at >= from_date)
            conditions.append(DataChangeLogModel.occurred_at < from_date)

        count_stmt = select(func.count()).select_from(DataChangeLogModel)
        stmt = select(DataChangeLogModel)

        if conditions:
            count_stmt = count_stmt.where(*conditions)
            stmt = stmt.where(*conditions)

        total = (await session.execute(count_stmt)).scalar_one()

        offset = max(page_index, 0) * page_size
        stmt = (
            stmt.order_by(DataChangeLogModel.occurred_at.desc())
            .offset(offset)
            .limit(page_size)
        )

        result = await session.execute(stmt)
        items = list(result.scalars().all())

        return {
            "items": items,
            "total": total,
            "page_index": page_index,
            "page_size": page_size,
        }


    @classmethod
    async def create_change_log_batch(
        cls,
        session: AsyncSession,
        create_data_list: list[DataChangeLogCreate],
    ) -> list[str]:

        if not create_data_list:
            return []
        event_updated_ids= []
        chunk_size = 500

        for i in range(0, len(create_data_list), chunk_size):
            chunk = create_data_list[i : i + chunk_size]
            payload = payload = [item.model_dump() for item in chunk]

            stmt = (
                insert(DataChangeLogModel)
                .values(payload)
                .on_conflict_do_nothing(index_elements=["source_service", "source_event_id"])
                .returning(DataChangeLogModel.source_event_id)
            )
            result = await session.execute(stmt)
            updated_list = list(result.scalars().all())
            event_updated_ids.extend(updated_list)

        total_received = len(create_data_list)
        total_inserted = len(event_updated_ids)
        total_duplicated = total_received - total_inserted

        stat_stmt = (
            insert(StatisticModel)
            .values(
                key="change_log_ingest",
                total_received=total_received,
                total_inserted=total_inserted,
                total_duplicated=total_duplicated,
            )
            .on_conflict_do_update(
                index_elements=["key"],
                set_={
                    "total_received": StatisticModel.total_received + total_received,
                    "total_inserted": StatisticModel.total_inserted + total_inserted,
                    "total_duplicated": StatisticModel.total_duplicated + total_duplicated,
                    "updated_at": func.now(),
                },
            )
        )
        await session.execute(stat_stmt)

        await session.commit()
        return event_updated_ids

    @classmethod
    async def get_duplicate_summary(
        cls,
        session: AsyncSession,
    ) -> dict[str, int | float]:
        stmt = select(
            func.coalesce(func.sum(StatisticModel.total_received), 0).label("total_received"),
            func.coalesce(func.sum(StatisticModel.total_duplicated), 0).label("total_duplicated"),
            func.coalesce(func.sum(StatisticModel.total_inserted), 0).label("total_inserted"),
        )

        row = (await session.execute(stmt)).one()
        total_received = int(row.total_received)
        total_duplicated = int(row.total_duplicated)
        total_inserted = int(row.total_inserted)

        duplicate_rate = (
            round((total_duplicated / total_received) * 100, 2)
            if total_received > 0
            else 0.0
        )

        return {
            "total_duplicated": total_duplicated,
            "duplicate_rate_pct": duplicate_rate,
            "total_received": total_received,
            "total_inserted": total_inserted,
        }



