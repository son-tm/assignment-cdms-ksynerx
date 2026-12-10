from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, insert, func, or_
from typing import Dict, Any, List, Optional
from app.db.models import Product
from app.schemas import ProductCreateModel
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
        payload = create_data.model_dump(exclude_unset=True)
        stmt = insert(Product).values(**payload).returning(Product)
        result = await session.execute(stmt)
        await session.commit()
        return result.scalar_one_or_none()
