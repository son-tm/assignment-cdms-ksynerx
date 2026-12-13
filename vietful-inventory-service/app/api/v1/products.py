from fastapi import APIRouter, Depends, HTTPException, Response, status, Header, Query
from app.schemas import ProductModel, ProductCreateModel, ProductUpdateModel
from typing import Annotated 
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.db_service import DbService

router = APIRouter(prefix="/products", tags=["Product managements"])

@router.get(
    "/",
    summary="Get list of product with filter buy product name and sku."
)
async def get_products(
    key_word: Annotated[str | None, Query()] = None,
    partner_skus: Annotated[list[str] | None, Query()] = None,
    skus: Annotated[list[str] | None, Query()] = None,
    page_index: int = 0,
    page_size: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    Get products with filter and pagination.
    """
    try:
        result = await DbService.get_product_list(db, key_word, partner_skus, skus, page_index, page_size)
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result

@router.get(
    "/{product_sku}",
    response_model = ProductModel,
    summary="Get product detail by sku"
)
async def get_product_detail(
    product_sku: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get product detail
    """
    try:
        result = await DbService.get_product_detail(db, product_sku)
        if result is None:
            raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Product not found!"
            )
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result

@router.post(
    "/",
    response_model = ProductModel,
    summary="Create product"
)
async def create_product(
    body: ProductCreateModel,
    db: AsyncSession = Depends(get_db)
):
    """
        Create new product
    """
    try:
        result = await DbService.create_product(db, body)
        if result is None:
            raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Product create fail!"
            )
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result

@router.patch(
    "/{product_id}",
    response_model = ProductModel,
    summary="Update product"
)
async def update_product(
    product_id: str,
    body: ProductUpdateModel,
    db: AsyncSession = Depends(get_db)
):
    """
        Update new product by sku
    """
    try:
        id = int(product_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found!"
        )
    try:

        result = await DbService.update_product(db, id, body)
        if result is None:
            raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Product update fail!"
            )
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Query to database failed!"
        )
    return result
    

    