from fastapi import APIRouter, Depends, HTTPException, status, Header, Query
from app.schemas import ChangeEventStatus, MarkAsProcessedBody
from typing import Annotated 
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.db_service import DbService
from datetime import time
from pydantic import AwareDatetime

router = APIRouter(prefix="/product-events", tags=["Product event manager"])

@router.get(
    "/",
    summary="Get list of product change events with filter and limited"
)
async def get_product_event_list(
    event_status: Annotated[list[ChangeEventStatus] | None, Query()] = ['PENDING'],
    from_date: Annotated[AwareDatetime | None, Query()] = None,
    to_date: Annotated[AwareDatetime | None, Query()] = None,
    page_index: int = 0,
    page_size: int = 100,
    mark_as_processing: bool = False,
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of product change events with filter and limited.
    """
    try:
        result = await DbService.get_product_change_event_list(db, event_status, from_date, to_date, page_index, page_size, mark_as_processing)
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result

@router.patch(
    "/mark-as-processed",
    summary="Mark list of change event as processed. Return number of updated row."
)
async def mark_change_event_as_processed(
    body: MarkAsProcessedBody,
    db: AsyncSession = Depends(get_db)
):
    """
    Mark list of change event as processed
    """
    try:
        event_ids = [int(id) for id in body.event_ids]
        result = await DbService.mark_events_processed(db, event_ids)
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result

@router.get(
    "/get-stats",
    summary="Get total events and how many by status"
)
async def get_stats(
    db: AsyncSession = Depends(get_db)
):
    """
    Get total events and how many by status
    """
    try:
        result = await DbService.get_outbox_event_stats(db)
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result

@router.get(
    "/create-a-duplicate",
    summary="Create a duplicate event by mark an event processed as pending"
)
async def get_stats(
    db: AsyncSession = Depends(get_db)
):
    """
    Create a duplicate event by mark an event processed as pending"
    """
    try:
        result = await DbService.create_a_duplicate(db)
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result

