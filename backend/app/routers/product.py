from typing import Annotated, Any, Literal
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.schemas.product_scheme import (
    ProductAttributeCreate,
    ProductAttributeResponse,
    ProductAttributeUpdate,
    ProductCategoryCreate,
    ProductCategoryItemResponse,
    ProductCreate,
    ProductDetailResponse,
    ProductImageCreate,
    ProductImageResponse,
    ProductImageUpdate,
    ProductListResponse,
    ProductUpdate,
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/product", tags=["Product"])

DbSession = Annotated[AsyncSession, Depends(get_db)]


@router.get("", response_model=ProductListResponse)
@router.get("/", response_model=ProductListResponse, include_in_schema=False)
async def get_products(
    db: DbSession,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(15, ge=1, le=100, description="Items per page"),
    search_id: int | None = Query(None, ge=1, description="Filter by Product ID"),
    search_name: str | None = Query(None, description="Search by product name"),
    category_id: int | None = Query(None, ge=1, description="Filter by Category ID"),
    price_from: float | None = Query(None, ge=0, description="Minimum price filter"),
    price_to: float | None = Query(None, ge=0, description="Maximum price filter"),
    min_price: float | None = Query(None, ge=0, include_in_schema=False),
    max_price: float | None = Query(None, ge=0, include_in_schema=False),
    status: int | None = Query(None, ge=0, le=1, description="Filter by status (0=Disabled, 1=Enabled)"),
    sort_by: Literal["name", "price", "category", "id"] = Query("id", description="Sort by field"),
    sort_order: Literal["asc", "desc"] = Query("asc", description="Sort order: asc or desc")
):
    effective_price_from = price_from if price_from is not None else min_price
    effective_price_to = price_to if price_to is not None else max_price

    return await ProductService.get_products(
        db=db,
        page=page,
        limit=limit,
        search_id=search_id,
        search_name=search_name,
        category_id=category_id,
        price_from=effective_price_from,
        price_to=effective_price_to,
        status=status,
        sort_by=sort_by,
        sort_order=sort_order
    )


@router.get("/{product_id}", response_model=ProductDetailResponse)
async def get_product(product_id: int, db: DbSession):
    return await ProductService.get_product_by_id(db, product_id)


@router.post("", response_model=ProductDetailResponse, status_code=201)
@router.post("/", response_model=ProductDetailResponse, status_code=201, include_in_schema=False)
async def create_product(data: ProductCreate, db: DbSession):
    return await ProductService.create_product(db, data)


@router.post("/{product_id}", response_model=ProductDetailResponse, status_code=201, include_in_schema=False)
async def create_product_with_id_param(product_id: int, data: ProductCreate, db: DbSession):
    return await ProductService.create_product(db, data)


@router.patch("/{product_id}", response_model=ProductDetailResponse)
async def update_product(product_id: int, data: ProductUpdate, db: DbSession):
    return await ProductService.update_product(db, product_id, data)


@router.delete("/{product_id}")
async def delete_product(product_id: int, db: DbSession):
    return await ProductService.delete_product(db, product_id)


@router.get("/{product_id}/image", response_model=list[ProductImageResponse])
async def get_product_images(product_id: int, db: DbSession):
    return await ProductService.get_images(db, product_id)


@router.get("/{product_id}/image/{product_image_id}", response_model=ProductImageResponse)
async def get_product_image(product_id: int, product_image_id: int, db: DbSession):
    return await ProductService.get_image(db, product_id, product_image_id)


@router.post("/{product_id}/image", response_model=ProductImageResponse, status_code=201)
async def create_product_image(product_id: int, data: ProductImageCreate, db: DbSession):
    return await ProductService.create_image(db, product_id, data)


@router.patch("/{product_id}/image/{product_image_id}", response_model=ProductImageResponse)
async def update_product_image(
    product_id: int, product_image_id: int, data: ProductImageUpdate, db: DbSession
):
    return await ProductService.update_image(db, product_id, product_image_id, data)


@router.delete("/{product_id}/image/{product_image_id}")
async def delete_product_image(product_id: int, product_image_id: int, db: DbSession):
    return await ProductService.delete_image(db, product_id, product_image_id)


@router.get("/{product_id}/category", response_model=list[ProductCategoryItemResponse])
async def get_product_categories(product_id: int, db: DbSession):
    return await ProductService.get_product_categories(db, product_id)


@router.get("/{product_id}/category/{product_category_id}", response_model=ProductCategoryItemResponse)
async def get_product_category(product_id: int, product_category_id: int, db: DbSession):
    return await ProductService.get_product_category(db, product_id, product_category_id)


@router.post("/{product_id}/category", response_model=ProductCategoryItemResponse, status_code=201)
async def add_product_category(product_id: int, data: ProductCategoryCreate, db: DbSession):
    return await ProductService.add_category_to_product(db, product_id, data)


@router.delete("/{product_id}/category/{product_category_id}")
async def delete_product_category(product_id: int, product_category_id: int, db: DbSession):
    return await ProductService.delete_product_category(db, product_id, product_category_id)


@router.get("/{product_id}/attribute", response_model=list[ProductAttributeResponse])
async def get_product_attributes(product_id: int, db: DbSession):
    return await ProductService.get_attributes(db, product_id)


@router.get("/{product_id}/attribute/{product_attribute_id}", response_model=ProductAttributeResponse)
async def get_product_attribute(product_id: int, product_attribute_id: int, db: DbSession):
    return await ProductService.get_attribute(db, product_id, product_attribute_id)


@router.post("/{product_id}/attribute", response_model=ProductAttributeResponse, status_code=201)
async def create_product_attribute(product_id: int, data: ProductAttributeCreate, db: DbSession):
    return await ProductService.create_attribute(db, product_id, data)


@router.patch("/{product_id}/attribute/{product_attribute_id}", response_model=ProductAttributeResponse)
async def update_product_attribute(
    product_id: int, product_attribute_id: int, data: ProductAttributeUpdate, db: DbSession
):
    return await ProductService.update_attribute(db, product_id, product_attribute_id, data)


@router.delete("/{product_id}/attribute/{product_attribute_id}")
async def delete_product_attribute(product_id: int, product_attribute_id: int, db: DbSession):
    return await ProductService.delete_attribute(db, product_id, product_attribute_id)


@router.get("/{product_id}/store", response_model=list[dict[str, Any]])
async def get_product_stores(product_id: int, db: DbSession):
    return await ProductService.get_product_stores(db, product_id)


@router.get("/{product_id}/store/{product_store_id}")
async def get_product_store(product_id: int, product_store_id: int, db: DbSession):
    return await ProductService.get_product_store(db, product_id, product_store_id)
