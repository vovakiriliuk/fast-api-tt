from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import HTTPException

from app.models.category import Category
from app.schemas.category_scheme import CategoryCreate, CategoryUpdate
from app.utils.category_tree import build_category_tree

class CategoryService:

    @staticmethod
    async def get_categories(
        db: AsyncSession,
        page: int = 1,
        limit: int = 15, 
        search_id: int | None = None, 
        status: int | None = None,
        search_name: str | None = None,
        sort_by: str = "tree",
        sort_order: str = "asc"
        ):

        query = select(Category)

        if search_id is not None:
            query = query.where(Category.id == search_id)

        if status is not None:
            from app.models.enums.status import Status
            query = query.where(Category.status == Status(status))

        result = await db.execute(query)

        categories = list(result.scalars().all())

        try:
            items = build_category_tree(categories)
        except Exception:
            items = [{
                "id": c.id,
                "name": c.name or "",
                "status": int(c.status),
                "origin": c.name or ""
            } for c in categories]

        if search_name:
            search = search_name.casefold()

            items = [item for item in items if search in item["name"].casefold()]

        if sort_by == "name":
            items.sort(key=lambda x: x["name"], reverse=(sort_order == "desc"))
        elif sort_by == "id":
            items.sort(key=lambda x: x["id"], reverse=(sort_order == "desc"))

        total = len(items)
        offset = (page - 1) * limit
        paginated_items = items[offset:offset + limit]

        response_items = [{
            "id": item["id"],
            "name": item["name"],
            "status": item["status"],
        } for item in paginated_items]

        return {
            "items": response_items,
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit
        }

    @staticmethod
    async def get_category_by_id(db: AsyncSession, category_id: int) -> Category:
        result = await db.execute(select(Category).where(Category.id == category_id))
        category = result.scalar_one_or_none()
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        return category

    @staticmethod
    async def create_category(db: AsyncSession, category_data: CategoryCreate) -> Category:
        parent_id = category_data.parent_category_id or None

        if parent_id is not None:
            parent = await db.get(Category, parent_id)

            if not parent:
                raise HTTPException(status_code=404,detail="Parent category not found")

        category = Category(
            **category_data.model_dump(exclude={"parent_category_id"}),
            parent_category_id = parent_id,
            date_added = datetime.now(),
            date_modified = datetime.now()
        )

        db.add(category)

        await db.commit()
        await db.refresh(category)

        return category

    @staticmethod
    async def update_category(db: AsyncSession, category_id: int, data: CategoryUpdate):
        category = await CategoryService.get_category_by_id(db, category_id)
        updated = data.model_dump(exclude_unset=True)

        if "parent_category_id" in updated:
            parent_id = updated["parent_category_id"] or None

            if parent_id == category_id:
                raise HTTPException(
                    status_code=400,
                    detail="Category cannot be its own parent"
                )

            if parent_id is not None:
                parent = await db.get(Category, parent_id)

                if not parent:
                    raise HTTPException(
                        status_code=404,
                        detail="Cannot find parent category"
                    )

                descendants = await CategoryService.get_descend(db, category_id)

                if parent_id in descendants:
                    raise HTTPException(
                        status_code=400,
                        detail="Circular hierarchy"
                    )

            updated["parent_category_id"] = parent_id

        for field,value in updated.items():
            setattr(category,field,value)

        category.date_modified = datetime.now()

        await db.commit()
        await db.refresh(category)

        return category

    @staticmethod
    async def get_descend(db: AsyncSession, category_id: int) -> set[int]:
        result = await db.execute(select(Category.id, Category.parent_category_id))
        relation = result.all()

        children = {}

        for child_id,parent_id in relation:
            children.setdefault(parent_id,[]).append(child_id)

        descend = set()
        stack = list(children.get(category_id,[]))

        while stack:
            current_id = stack.pop()
            if current_id in descend:
                raise HTTPException(status_code=400, detail="Circular hierarchy")

            descend.add(current_id)
            stack.extend(children.get(current_id,[]))

        return descend

    @staticmethod
    async def delete_category(db: AsyncSession, category_id: int):
        await CategoryService.get_category_by_id(db, category_id)

        descend = await CategoryService.get_descend(db, category_id)
        ids_to_delete = descend | {category_id}

        try:
            result = await db.execute(
                select(Category).where(Category.id.in_(ids_to_delete))
            )
            categories = result.scalars().all()

            for category in categories:
                await db.delete(category)

            await db.commit()

        except Exception:
            await db.rollback()
            raise

        return {
            "msg": "Category and descendants deleted",
            "deleted_ids": list(ids_to_delete)
        }