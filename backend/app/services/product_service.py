from datetime import datetime
from typing import Literal

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.category import Category
from app.models.enums.status import Status
from app.models.product import Product
from app.models.product_attribute import ProductAttribute
from app.models.product_category import ProductCategory
from app.models.product_image import ProductImage
from app.schemas.product_scheme import (
    ProductAttributeCreate,
    ProductAttributeUpdate,
    ProductCreate,
    ProductImageCreate,
    ProductImageUpdate,
    ProductUpdate,
    ProductCategoryCreate,
)
from app.utils.category_tree import build_category_tree


class ProductService:

    @staticmethod
    async def get_category_path_map(db: AsyncSession) -> dict[int, dict[str, str]]:
        result = await db.execute(select(Category))
        categories = list(result.scalars().all())
        if not categories:
            return {}
        try:
            tree = build_category_tree(categories)
            return {
                item["id"]: {
                    "name": item.get("origin") or item.get("name", ""),
                    "path": item.get("name", "")
                }
                for item in tree
            }
        except Exception:
            return {
                c.id: {
                    "name": c.name or "",
                    "path": c.name or ""
                }
                for c in categories
            }

    @staticmethod
    async def get_products(
        db: AsyncSession,
        page: int = 1,
        limit: int = 15,
        search_id: int | None = None,
        search_name: str | None = None,
        category_id: int | None = None,
        price_from: float | None = None,
        price_to: float | None = None,
        status: int | None = None,
        sort_by: Literal["name", "price", "category", "id"] = "id",
        sort_order: Literal["asc", "desc"] = "asc"
    ):
        base_filters = []

        if search_id is not None:
            base_filters.append(Product.product_id == search_id)

        if search_name:
            search_str = f"%{search_name.strip()}%"
            base_filters.append(Product.name.ilike(search_str))

        if status is not None:
            base_filters.append(Product.status == Status(status))

        if price_from is not None:
            base_filters.append(Product.price >= price_from)

        if price_to is not None:
            base_filters.append(Product.price <= price_to)

        if category_id is not None:
            base_filters.append(Product.categories.any(ProductCategory.category_id == category_id))

        count_query = select(func.count(Product.product_id))
        if base_filters:
            count_query = count_query.where(*base_filters)
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        query = select(Product).options(
            selectinload(Product.categories).selectinload(ProductCategory.category)
        )
        if base_filters:
            query = query.where(*base_filters)

        if sort_by == "name":
            order_expr = Product.name.desc() if sort_order == "desc" else Product.name.asc()
            query = query.order_by(order_expr, Product.product_id.asc())
        elif sort_by == "price":
            order_expr = Product.price.desc() if sort_order == "desc" else Product.price.asc()
            query = query.order_by(order_expr, Product.product_id.asc())
        elif sort_by == "category":
            query = query.outerjoin(Product.categories).outerjoin(ProductCategory.category)
            query = query.group_by(Product.product_id)
            min_cat = func.coalesce(func.min(Category.name), "")
            order_expr = min_cat.desc() if sort_order == "desc" else min_cat.asc()
            query = query.order_by(order_expr, Product.product_id.asc())
        else:
            order_expr = Product.product_id.desc() if sort_order == "desc" else Product.product_id.asc()
            query = query.order_by(order_expr)

        offset = (page - 1) * limit
        query = query.offset(offset).limit(limit)

        result = await db.execute(query)
        products = result.scalars().unique().all()

        category_map = await ProductService.get_category_path_map(db)

        response_items = []
        for p in products:
            cat_paths = []
            for pc in p.categories:
                info = category_map.get(pc.category_id)
                if info and info["path"]:
                    cat_paths.append(info["path"])
                elif pc.category and pc.category.name:
                    cat_paths.append(pc.category.name)
            response_items.append({
                "product_id": p.product_id,
                "name": p.name,
                "category_path": cat_paths,
                "price": float(p.price)
            })

        return {
            "items": response_items,
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit if limit > 0 else 0
        }

    @staticmethod
    async def get_raw_product_by_id(db: AsyncSession, product_id: int) -> Product:
        query = (
            select(Product)
            .where(Product.product_id == product_id)
            .options(
                selectinload(Product.categories).selectinload(ProductCategory.category),
                selectinload(Product.attributes),
                selectinload(Product.images)
            )
        )
        result = await db.execute(query)
        product = result.scalar_one_or_none()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product

    @staticmethod
    async def get_product_by_id(db: AsyncSession, product_id: int) -> dict:
        product = await ProductService.get_raw_product_by_id(db, product_id)
        category_map = await ProductService.get_category_path_map(db)

        cat_list = []
        for pc in product.categories:
            info = category_map.get(pc.category_id, {})
            cat_name = info.get("name") or (pc.category.name if pc.category else "")
            cat_path = info.get("path") or cat_name
            cat_list.append({
                "product_category_id": pc.product_category_id,
                "category_id": pc.category_id,
                "name": cat_name,
                "path": cat_path
            })

        attrs = [
            {
                "product_attribute_id": a.product_attribute_id,
                "product_id": a.product_id,
                "group_name": a.group_name,
                "name": a.name,
                "value": a.value,
                "sort_order": a.sort_order or 0
            }
            for a in sorted(product.attributes, key=lambda x: (x.sort_order or 0, x.product_attribute_id))
        ]

        imgs = [
            {
                "product_image_id": i.product_image_id,
                "product_id": i.product_id,
                "image_url": i.image_url,
                "sort_order": i.sort_order or 0
            }
            for i in sorted(product.images, key=lambda x: (x.sort_order or 0, x.product_image_id))
        ]

        stores: list[dict] = []

        manufacturer = None
        if product.manufacturer_id:
            manufacturer = {
                "manufacturer_id": product.manufacturer_id,
                "name": f"Manufacturer {product.manufacturer_id}"
            }

        return {
            "product_id": product.product_id,
            "name": product.name,
            "description": product.description,
            "seo_keyword": product.seo_keyword,
            "meta_title": product.meta_title,
            "meta_description": product.meta_description,
            "meta_keywords": product.meta_keywords,
            "image_url": product.image_url,
            "status": int(product.status),
            "date_added": product.date_added,
            "date_modified": product.date_modified,
            "price": float(product.price),
            "model": product.model,
            "manufacturer_id": product.manufacturer_id,
            "rating": float(product.rating),
            "viewed": int(product.viewed),
            "categories": cat_list,
            "attributes": attrs,
            "images": imgs,
            "stores": stores,
            "manufacturer": manufacturer
        }

    @staticmethod
    async def create_product(db: AsyncSession, data: ProductCreate) -> dict:
        now = datetime.now()
        status_val = Status(data.status)

        category_ids: list[int] = []
        if data.categories:
            for item in data.categories:
                if isinstance(item, int):
                    category_ids.append(item)
                elif hasattr(item, "category_id"):
                    category_ids.append(item.category_id)
                elif isinstance(item, dict) and "category_id" in item:
                    category_ids.append(item["category_id"])

        if category_ids:
            unique_cat_ids = list(set(category_ids))
            existing_cats_res = await db.execute(
                select(Category.id).where(Category.id.in_(unique_cat_ids))
            )
            found_ids = set(existing_cats_res.scalars().all())
            for cid in unique_cat_ids:
                if cid not in found_ids:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Category with ID {cid} not found"
                    )

        product = Product(
            name=data.name,
            description=data.description,
            seo_keyword=data.seo_keyword,
            meta_title=data.meta_title,
            meta_description=data.meta_description,
            meta_keywords=data.meta_keywords,
            image_url=data.image_url,
            status=status_val,
            date_added=now,
            date_modified=now,
            price=data.price,
            model=data.model,
            manufacturer_id=data.manufacturer_id or 0,
            rating=data.rating,
            viewed=data.viewed
        )
        db.add(product)
        await db.flush()

        if category_ids:
            seen_ids = set()
            for cid in category_ids:
                if cid not in seen_ids:
                    seen_ids.add(cid)
                    db.add(ProductCategory(product_id=product.product_id, category_id=cid))

        if data.attributes:
            for attr in data.attributes:
                db.add(
                    ProductAttribute(
                        product_id=product.product_id,
                        group_name=attr.group_name,
                        name=attr.name,
                        value=attr.value,
                        sort_order=attr.sort_order
                    )
                )

        if data.images:
            for img in data.images:
                db.add(
                    ProductImage(
                        product_id=product.product_id,
                        image_url=img.image_url,
                        sort_order=img.sort_order
                    )
                )

        await db.commit()
        return await ProductService.get_product_by_id(db, product.product_id)

    @staticmethod
    async def update_product(db: AsyncSession, product_id: int, data: ProductUpdate) -> dict:
        product = await db.get(Product, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        update_data = data.model_dump(exclude_unset=True)
        update_data.pop("product_id", None)
        update_data.pop("date_added", None)
        update_data.pop("date_modified", None)

        if "status" in update_data and update_data["status"] is not None:
            update_data["status"] = Status(update_data["status"])

        for field, value in update_data.items():
            setattr(product, field, value)

        product.date_modified = datetime.now()
        await db.commit()
        return await ProductService.get_product_by_id(db, product_id)

    @staticmethod
    async def delete_product(db: AsyncSession, product_id: int):
        product = await db.get(Product, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        await db.delete(product)
        await db.commit()
        return {
            "message": "Product and associated records deleted",
            "product_id": product_id
        }

    @staticmethod
    async def get_images(db: AsyncSession, product_id: int) -> list[ProductImage]:
        await ProductService.ensure_product_exists(db, product_id)
        result = await db.execute(
            select(ProductImage)
            .where(ProductImage.product_id == product_id)
            .order_by(ProductImage.sort_order.asc(), ProductImage.product_image_id.asc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_image(db: AsyncSession, product_id: int, product_image_id: int) -> ProductImage:
        await ProductService.ensure_product_exists(db, product_id)
        result = await db.execute(
            select(ProductImage).where(
                ProductImage.product_id == product_id,
                ProductImage.product_image_id == product_image_id
            )
        )
        image = result.scalar_one_or_none()
        if not image:
            raise HTTPException(status_code=404, detail="Product image not found")
        return image

    @staticmethod
    async def create_image(db: AsyncSession, product_id: int, data: ProductImageCreate) -> ProductImage:
        await ProductService.ensure_product_exists(db, product_id)
        image = ProductImage(
            product_id=product_id,
            image_url=data.image_url,
            sort_order=data.sort_order
        )
        db.add(image)
        await db.commit()
        await db.refresh(image)
        return image

    @staticmethod
    async def update_image(
        db: AsyncSession, product_id: int, product_image_id: int, data: ProductImageUpdate
    ) -> ProductImage:
        image = await ProductService.get_image(db, product_id, product_image_id)
        update_data = data.model_dump(exclude_unset=True)
        update_data.pop("product_id", None)
        update_data.pop("product_image_id", None)

        for field, value in update_data.items():
            setattr(image, field, value)

        await db.commit()
        await db.refresh(image)
        return image

    @staticmethod
    async def delete_image(db: AsyncSession, product_id: int, product_image_id: int):
        image = await ProductService.get_image(db, product_id, product_image_id)
        await db.delete(image)
        await db.commit()
        return {
            "message": "Product image deleted",
            "product_image_id": product_image_id
        }

    @staticmethod
    async def get_product_categories(db: AsyncSession, product_id: int) -> list[dict]:
        await ProductService.ensure_product_exists(db, product_id)
        result = await db.execute(
            select(ProductCategory)
            .where(ProductCategory.product_id == product_id)
            .options(selectinload(ProductCategory.category))
        )
        links = result.scalars().all()
        category_map = await ProductService.get_category_path_map(db)

        items = []
        for link in links:
            info = category_map.get(link.category_id, {})
            cat_name = info.get("name") or (link.category.name if link.category else "")
            cat_path = info.get("path") or cat_name
            items.append({
                "product_category_id": link.product_category_id,
                "product_id": link.product_id,
                "category_id": link.category_id,
                "name": cat_name,
                "path": cat_path
            })
        return items

    @staticmethod
    async def get_product_category(
        db: AsyncSession, product_id: int, product_category_id: int
    ) -> dict:
        await ProductService.ensure_product_exists(db, product_id)
        result = await db.execute(
            select(ProductCategory)
            .where(
                ProductCategory.product_id == product_id,
                ProductCategory.product_category_id == product_category_id
            )
            .options(selectinload(ProductCategory.category))
        )
        link = result.scalar_one_or_none()
        if not link:
            raise HTTPException(status_code=404, detail="Product category link not found")

        category_map = await ProductService.get_category_path_map(db)
        info = category_map.get(link.category_id, {})
        cat_name = info.get("name") or (link.category.name if link.category else "")
        cat_path = info.get("path") or cat_name

        return {
            "product_category_id": link.product_category_id,
            "product_id": link.product_id,
            "category_id": link.category_id,
            "name": cat_name,
            "path": cat_path
        }

    @staticmethod
    async def add_category_to_product(
        db: AsyncSession, product_id: int, data: ProductCategoryCreate
    ) -> dict:
        await ProductService.ensure_product_exists(db, product_id)
        category = await db.get(Category, data.category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")

        existing = await db.execute(
            select(ProductCategory).where(
                ProductCategory.product_id == product_id,
                ProductCategory.category_id == data.category_id
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=400,
                detail="Category already linked to this product"
            )

        link = ProductCategory(product_id=product_id, category_id=data.category_id)
        db.add(link)
        await db.commit()
        await db.refresh(link)

        category_map = await ProductService.get_category_path_map(db)
        info = category_map.get(category.id, {})
        cat_name = info.get("name") or category.name or ""
        cat_path = info.get("path") or cat_name

        return {
            "product_category_id": link.product_category_id,
            "product_id": link.product_id,
            "category_id": link.category_id,
            "name": cat_name,
            "path": cat_path
        }

    @staticmethod
    async def delete_product_category(
        db: AsyncSession, product_id: int, product_category_id: int
    ):
        await ProductService.ensure_product_exists(db, product_id)
        result = await db.execute(
            select(ProductCategory).where(
                ProductCategory.product_id == product_id,
                ProductCategory.product_category_id == product_category_id
            )
        )
        link = result.scalar_one_or_none()
        if not link:
            raise HTTPException(status_code=404, detail="Product category link not found")

        await db.delete(link)
        await db.commit()
        return {
            "message": "Product category link deleted",
            "product_category_id": product_category_id
        }

    @staticmethod
    async def get_attributes(db: AsyncSession, product_id: int) -> list[ProductAttribute]:
        await ProductService.ensure_product_exists(db, product_id)
        result = await db.execute(
            select(ProductAttribute)
            .where(ProductAttribute.product_id == product_id)
            .order_by(ProductAttribute.sort_order.asc(), ProductAttribute.product_attribute_id.asc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_attribute(
        db: AsyncSession, product_id: int, product_attribute_id: int
    ) -> ProductAttribute:
        await ProductService.ensure_product_exists(db, product_id)
        result = await db.execute(
            select(ProductAttribute).where(
                ProductAttribute.product_id == product_id,
                ProductAttribute.product_attribute_id == product_attribute_id
            )
        )
        attr = result.scalar_one_or_none()
        if not attr:
            raise HTTPException(status_code=404, detail="Product attribute not found")
        return attr

    @staticmethod
    async def create_attribute(
        db: AsyncSession, product_id: int, data: ProductAttributeCreate
    ) -> ProductAttribute:
        await ProductService.ensure_product_exists(db, product_id)
        attr = ProductAttribute(
            product_id=product_id,
            group_name=data.group_name,
            name=data.name,
            value=data.value,
            sort_order=data.sort_order
        )
        db.add(attr)
        await db.commit()
        await db.refresh(attr)
        return attr

    @staticmethod
    async def update_attribute(
        db: AsyncSession, product_id: int, product_attribute_id: int, data: ProductAttributeUpdate
    ) -> ProductAttribute:
        attr = await ProductService.get_attribute(db, product_id, product_attribute_id)
        update_data = data.model_dump(exclude_unset=True)
        update_data.pop("product_id", None)
        update_data.pop("product_attribute_id", None)

        for field, value in update_data.items():
            setattr(attr, field, value)

        await db.commit()
        await db.refresh(attr)
        return attr

    @staticmethod
    async def delete_attribute(db: AsyncSession, product_id: int, product_attribute_id: int):
        attr = await ProductService.get_attribute(db, product_id, product_attribute_id)
        await db.delete(attr)
        await db.commit()
        return {
            "message": "Product attribute deleted",
            "product_attribute_id": product_attribute_id
        }

    @staticmethod
    async def get_product_stores(db: AsyncSession, product_id: int) -> list[dict]:
        await ProductService.ensure_product_exists(db, product_id)
        return []

    @staticmethod
    async def get_product_store(db: AsyncSession, product_id: int, product_store_id: int):
        await ProductService.ensure_product_exists(db, product_id)
        raise HTTPException(
            status_code=404,
            detail=f"Store {product_store_id} not found for product {product_id}. Stores are not supported by the current database schema."
        )

    @staticmethod
    async def ensure_product_exists(db: AsyncSession, product_id: int):
        product = await db.get(Product, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
