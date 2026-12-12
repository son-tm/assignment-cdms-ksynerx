from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, insert, func, or_, update
from typing import Dict, Any, List, Optional
from app.db.models import DataChangeLogModel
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
            stmt.order_by(DataChangeLogModel.change_id.desc())
            .offset(offset)
            .limit(page_size)
        )

        result = await session.execute(stmt)
        items = list(result.scalars().all())
        print({
            "items": items,
            "total": total,
            "page_index": page_index,
            "page_size": page_size,
        })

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
    ) -> DataChangeLogModel | None:

        if not create_data_list:
            return 0
        total_updated = 0
        chunk_size = 500

        for i in range(0, len(create_data_list), chunk_size):
            chunk = create_data_list[i : i + chunk_size]
            payload = payload = [item.model_dump() for item in chunk]

            stmt = (
                insert(DataChangeLogModel)
                .values(payload)
                .on_conflict_do_nothing(index_elements=["source_service", "source_event_id"])
            )
            result = await session.execute(stmt)
            total_updated += result.rowcount or 0

        await session.commit()
        return total_updated


