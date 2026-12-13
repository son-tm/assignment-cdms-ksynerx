from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, insert, func, or_, update, text
from typing import Dict, Any, List, Optional
from app.db.models import Product, ProductOutboxEvent
from app.schemas import ProductCreateModel, ProductUpdateModel
from datetime import datetime, timedelta, timezone
class DbService:
    @classmethod
    async def get_product_list(
        cls,
        session: AsyncSession,
        key_word: str | None = None,
        partner_skus: list[str] | None = None,
        skus: list[str] | None = None,
        page_index: int = 0,
        page_size: int = 10,
    ) -> Dict[str, Any]:
        conditions = []

        if key_word:
            pattern = f"%{key_word.strip()}%"
            conditions.append(
                or_(
                    Product.product_name.ilike(pattern),
                    Product.sku.ilike(pattern),
                )
            )

        if partner_skus:
            conditions.append(Product.partner_sku.in_(partner_skus))

        if skus:
            conditions.append(Product.sku.in_(skus))

        count_stmt = select(func.count()).select_from(Product)
        stmt = select(Product)

        if conditions:
            count_stmt = count_stmt.where(*conditions)
            stmt = stmt.where(*conditions)

        total = (await session.execute(count_stmt)).scalar_one()

        offset = max(page_index, 0) * page_size
        stmt = (
            stmt.order_by(Product.product_id.desc())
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
    async def get_product_detail(
        cls,
        session: AsyncSession,
        sku: str ,
    ) -> Optional[Dict[str, Any]]:
        stmt = select(Product).where(Product.sku == sku)
        result = await session.execute(stmt)
        item = result.scalar_one_or_none()
        if item:
            return item
        return None


    @classmethod
    async def create_product(
        cls,
        session: AsyncSession,
        create_data: ProductCreateModel,
    ) -> Product | None:
        async with session.begin():
            payload = create_data.model_dump(exclude_unset=True)
            stmt = insert(Product).values(**payload).returning(Product)
            result = await session.execute(stmt)
            created_product = result.scalar_one_or_none()
            
            if created_product is None:
                raise LookupError(f"Product created not found")
            oubox_stmt = (
                        insert(ProductOutboxEvent)
                        .values({
                            "aggregate_id": created_product.product_id,
                            "event_type":  "Create",
                            "payload": payload,
                            })
                        .returning(ProductOutboxEvent)
                        )
            outbox_result = await session.execute(oubox_stmt)
            new_outbox_event = outbox_result.scalar_one_or_none()
            if new_outbox_event is None:
                raise LookupError(f"Create outbox event not found")
        return created_product


    @classmethod
    async def update_product(
        cls,
        session: AsyncSession,
        product_id: int,
        update_data: ProductUpdateModel,
    ) -> Product:
        payload = update_data.model_dump(exclude_unset=True)

        async with session.begin():
            stmt = (
                    update(Product)
                    .where(Product.product_id == product_id)
                    .values(**payload)
                    .returning(Product)
                    )
            
            result = await session.execute(stmt)
            updated_product = result.scalar_one_or_none()

            if updated_product is None:
                raise LookupError(f"Product with id {product_id} not found")

            oubox_stmt = (
                        insert(ProductOutboxEvent)
                        .values({
                            "aggregate_id": updated_product.product_id,
                            "event_type":  "Update",
                            "payload": payload,
                            })
                        .returning(ProductOutboxEvent)
                        )
            outbox_result = await session.execute(oubox_stmt)
            new_outbox_event = outbox_result.scalar_one_or_none()
            if new_outbox_event is None:
                raise LookupError(f"Update outbox event not found")

        return updated_product


    @classmethod
    async def get_product_change_event_list(
        cls,
        session: AsyncSession,
        status: list[str] ,
        from_date: datetime | None = None,
        to_date: datetime | None = None,
        page_index: int = 0,
        page_size: int = 100,
        mark_as_processing: bool = False
    ) -> Dict[str, Any]:
        conditions = []

        conditions.append(ProductOutboxEvent.status.in_(status))

        count_stmt = select(func.count()).select_from(ProductOutboxEvent)
        stmt = select(ProductOutboxEvent)
        if from_date and to_date:
            conditions.append(ProductOutboxEvent.created_at >= from_date)
            conditions.append(ProductOutboxEvent.created_at < to_date)

        if conditions:
            count_stmt = count_stmt.where(*conditions)
            stmt = stmt.where(*conditions)
        if mark_as_processing:
            stmt = stmt.with_for_update(skip_locked=True)
        total = (await session.execute(count_stmt)).scalar_one()

        offset = max(page_index, 0) * page_size
        stmt = (
            stmt.order_by(ProductOutboxEvent.event_id.desc())
            .offset(offset)
            .limit(page_size)
        )

        result = await session.execute(stmt)
        items = list(result.scalars().all())

        if mark_as_processing:
            for item in items:
                item.status = "PROCESSING"
                item.processed_at = func.now()
            await session.commit()

        return {
            "items": items,
            "total": total,
            "page_index": page_index,
            "page_size": page_size,
        }


    @classmethod
    async def mark_events_processed(
        cls,
        session: AsyncSession,
        event_ids: list[int],
    ) -> int:
        if not event_ids:
            return 0
        # print(event_ids)
        unique_ids = list(set(event_ids))
        total_updated = 0
        chunk_size = 500

        for i in range(0, len(unique_ids), chunk_size):
            chunk = unique_ids[i : i + chunk_size]
            stmt = (
                update(ProductOutboxEvent)
                .where(
                    ProductOutboxEvent.event_id == func.any(chunk),
                    ProductOutboxEvent.status != "PROCESSED",
                )
                .values(
                    status="PROCESSED",
                    processed_at=func.now(),
                )
            )
            result = await session.execute(stmt)
            total_updated += result.rowcount or 0

        await session.commit()
        return total_updated

    
    @classmethod
    async def mark_events_retry(
        cls,
        session: AsyncSession,
        timeout_minutes: int = 5,
        max_retries: int = 3,
    ) -> int:

        cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=timeout_minutes)

        stmt = (
            select(ProductOutboxEvent)
            .where(
                ProductOutboxEvent.status == "PROCESSING",
                ProductOutboxEvent.processed_at.is_not(None),
                ProductOutboxEvent.processed_at < func.now() - text("INTERVAL '5 minutes'")
            )
            .with_for_update(skip_locked=True)
        )

        result = await session.execute(stmt)
        stuck_events = result.scalars().all()

        if not stuck_events:
            return {"retried": 0, "failed": 0}

        retried = 0
        failed = 0

        for event in stuck_events:
            if event.retry_count >= max_retries:
                event.status = "FAILED"
                event.last_error = f"Processing timeout after {timeout_minutes} minutes (max retries exceeded)"
                failed += 1
            else:
                event.retry_count += 1
                event.status = "PENDING"
                event.processed_at = None 
                event.last_error = f"Processing timeout after {timeout_minutes} minutes, requeued"
                retried += 1

        await session.commit()
        return {"retried": retried, "failed": failed}

    @classmethod
    async def get_outbox_event_stats(cls, db: AsyncSession) -> dict:
        stmt = (
            select(
                ProductOutboxEvent.status,
                func.count(ProductOutboxEvent.event_id).label("count"),
            )
            .group_by(ProductOutboxEvent.status)
        )

        result = await db.execute(stmt)
        rows = result.all()

        by_status = {status: count for status, count in rows}
        total = sum(by_status.values())

        return {
            "total": total,
            "by_status": by_status,
        }

    @classmethod
    async def create_a_duplicate(cls, db: AsyncSession) -> dict:
        stmt = (
            select(ProductOutboxEvent)
            .where(ProductOutboxEvent.status == "PROCESSED")
            .order_by(ProductOutboxEvent.event_id.desc())
            .limit(1)
            .with_for_update(skip_locked=True)
        )

        result = await db.execute(stmt)
        event = result.scalar_one_or_none()

        if not event:
            return {"updated": False, "event_id": None}

        event.status = "PENDING"
        event.processed_at = None

        await db.commit()

        return {
            "updated": True,
            "event_id": event.event_id,
        }
