from fastapi import APIRouter, Depends, HTTPException, status, Header, Query
from app.schemas import ChangeEventStatus
from typing import Annotated 
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.db_service import DbService
from datetime import time

router = APIRouter(prefix="/product-events", tags=["Product event manager"])

@router.get(
    "/",
    summary="Get list of product change events with filter and limited"
)
async def get_product_event_list(
    status: Annotated[list[ChangeEventStatus] | None, Query()] = ['PENDING'],
    created_from: Annotated[ time | None, Query()] = None,
    page_index: int = 0,
    page_size: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of product change events with filter and limited.
    """
    try:
        result = await DbService.get_product_change_event_list(db, status, created_from, page_index, page_size)
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result

@router.put(
    "/mark-as-processed",
    summary="Mark list of change event as processed. Return number of updated row."
)
async def mark_change_event_as_processed(
    body: ChangeEventStatus,
    db: AsyncSession = Depends(get_db)
):
    """
    Mark list of change event as processed
    """
    try:
        event_ids = body
        result = await DbService.mark_events_processed(db, event_ids)
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result

