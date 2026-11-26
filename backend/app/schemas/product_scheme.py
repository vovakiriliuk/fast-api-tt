from datetime import datetime
from typing import Any, Union
from pydantic import BaseModel, ConfigDict, Field, AliasChoices, field_validator


class ProductImageCreate(BaseModel):
    image_url: str = Field(min_length=1, max_length=255, validation_alias=AliasChoices("image_url", "image"))
    sort_order: int = Field(default=0, ge=0)


class ProductImageUpdate(BaseModel):
    image_url: str | None = Field(default=None, min_length=1, max_length=255, validation_alias=AliasChoices("image_url", "image"))
    sort_order: int | None = Field(default=None, ge=0)


class ProductImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_image_id: int
    product_id: int
    image_url: str | None
    sort_order: int


class ProductAttributeCreate(BaseModel):
    group_name: str | None = None
    name: str = Field(min_length=1, max_length=70)
    value: str = Field(min_length=1, max_length=255)
    sort_order: int = Field(default=0, ge=0)


class ProductAttributeUpdate(BaseModel):
    group_name: str | None = None
    name: str | None = Field(default=None, min_length=1, max_length=70)
    value: str | None = Field(default=None, min_length=1, max_length=255)
    sort_order: int | None = Field(default=None, ge=0)


class ProductAttributeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_attribute_id: int
    product_id: int
    group_name: str | None
    name: str
    value: str
    sort_order: int


class ProductCategoryCreate(BaseModel):
    category_id: int = Field(ge=1)


class ProductCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_category_id: int
    product_id: int
    category_id: int
    category_name: str | None = None
    category_path: str | None = None


class ProductCategoryItemResponse(BaseModel):
    product_category_id: int
    category_id: int
    name: str
    path: str | None = None


class CategoryInputItem(BaseModel):
    category_id: int = Field(ge=1)


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=70)
    description: str | None = None
    seo_keyword: str | None = None
    meta_title: str | None = None
    meta_description: str | None = None
    meta_keywords: str | None = None

    image_url: str | None = Field(default=None, validation_alias=AliasChoices("image_url", "image"))
    status: int = Field(default=0, ge=0, le=1)

    price: float = Field(default=0.0, ge=0)
    model: str | None = None
    manufacturer_id: int | None = Field(default=0, ge=0)
    rating: float = Field(default=0.0, ge=0)
    viewed: int = Field(default=0, ge=0)

    categories: list[Union[int, CategoryInputItem]] | None = None
    attributes: list[ProductAttributeCreate] | None = None
    images: list[ProductImageCreate] | None = None


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=70)
    description: str | None = None
    seo_keyword: str | None = None
    meta_title: str | None = None
    meta_description: str | None = None
    meta_keywords: str | None = None
    image_url: str | None = Field(default=None, validation_alias=AliasChoices("image_url", "image"))
    status: int | None = Field(default=None, ge=0, le=1)
    price: float | None = Field(default=None, ge=0)
    model: str | None = None
    manufacturer_id: int | None = Field(default=None, ge=0)
    rating: float | None = Field(default=None, ge=0)
    viewed: int | None = Field(default=None, ge=0)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    name: str
    description: str | None
    seo_keyword: str | None
    meta_title: str | None
    meta_description: str | None
    meta_keywords: str | None

    price: float
    model: str | None
    manufacturer_id: int | None
    rating: float
    viewed: int

    image_url: str | None = Field(default=None, validation_alias=AliasChoices("image_url", "image"))
    status: int
    date_added: datetime
    date_modified: datetime


class ProductDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    name: str
    description: str | None = None
    seo_keyword: str | None = None
    meta_title: str | None = None
    meta_description: str | None = None
    meta_keywords: str | None = None

    price: float
    model: str | None = None
    manufacturer_id: int | None = None
    rating: float
    viewed: int

    image_url: str | None = Field(default=None, validation_alias=AliasChoices("image_url", "image"))
    status: int
    date_added: datetime
    date_modified: datetime

    categories: list[ProductCategoryItemResponse] = []
    attributes: list[ProductAttributeResponse] = []
    images: list[ProductImageResponse] = []
    stores: list[dict[str, Any]] = []
    manufacturer: dict[str, Any] | None = None


class ProductListItem(BaseModel):
    product_id: int
    name: str
    category_path: list[str]
    price: float


class ProductListResponse(BaseModel):
    items: list[ProductListItem]
    total: int
    page: int
    limit: int
    pages: int
