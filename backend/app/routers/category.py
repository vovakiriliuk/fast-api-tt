from typing import Annotated, Literal
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.schemas.category_scheme import CategoryCreate, CategoryUpdate, CategoryResponse, CategoryListResponce
from app.services.category_service import CategoryService

router = APIRouter(prefix="/category",tags=["Category"])

DbSession = Annotated[AsyncSession,Depends(get_db)]

@router.get("", response_model=CategoryListResponce)
@router.get("/", response_model=CategoryListResponce, include_in_schema=False)
async def get_categories(
    db: DbSession,
    page: int = Query(1, ge=1),
    limit: int = Query(15, ge=1, le=100),

    search_id: int | None = Query(None, ge=1),
    search_name: str | None = None,

    status: int | None = None,

    sort_by: Literal["tree", "name", "id"] = "tree",
    sort_order: Literal["asc", "desc"] = "asc"
):
    return await CategoryService.get_categories(
        db=db,
        page=page,
        limit=limit,
        search_id=search_id,
        search_name=search_name,
        status=status,
        sort_by=sort_by,
        sort_order=sort_order
    )

@router.get("/{category_id}",response_model=CategoryResponse)
async def get_category(category_id: int,db: DbSession):
    return await CategoryService.get_category_by_id(db,category_id)

@router.post("", response_model=CategoryResponse, status_code=201)
@router.post("/", response_model=CategoryResponse, status_code=201, include_in_schema=False)
async def create_category(data: CategoryCreate,db: DbSession):
    return await CategoryService.create_category(db,data)

@router.patch("/{category_id}",response_model=CategoryResponse)
async def update_category(category_id: int,data: CategoryUpdate,db: DbSession):
    return await CategoryService.update_category(db,category_id,data)

@router.delete("/{category_id}")
async def delete_category(category_id: int,db: DbSession):
    return await CategoryService.delete_category(db,category_id)