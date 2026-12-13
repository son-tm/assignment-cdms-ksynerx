from fastapi import APIRouter, Depends, HTTPException, Response, status, Header, Query, UploadFile
from app.schemas import DataChangeLog, DataChangeLogCreate
from typing import Annotated 
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.db_service import DbService
from pydantic import AwareDatetime

router = APIRouter(prefix="/change-logs", tags=["Change logs management"])

@router.get(
    "/",
    summary="Get list of change log with filter and pagination"
)
async def get_products(
    entity_type: Annotated[str | None, Query()] = None,
    entity_id: Annotated[list[str] | None, Query()] = None,
    from_date: Annotated[AwareDatetime | None, Query()] = None,
    to_date: Annotated[AwareDatetime | None, Query()] = None,
    page_index: int = 0,
    page_size: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of change log with filter and pagination.
    """
    try:
        result = await DbService.get_change_log_list(db, entity_type, entity_id, from_date, to_date,page_index, page_size)
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result

@router.post(
    "/bulk-create",
    summary="Create change log with excel file"
)
async def get_product_detail(
    file: UploadFile,
    db: AsyncSession = Depends(get_db)
):
    """
    Get product detail
    """
    # TODO: create helper convert excel to create model, then call DbService
    
    return "success"

@router.get(
    "/metrics",
    summary="Get duplicate log metrics"
)
async def get_change_log_metrics(
    db: AsyncSession = Depends(get_db)
):
    """
    Get duplicate log metrics
    """
    try:
        result = await DbService.get_duplicate_summary(db)
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result



    