from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field,field_validator

class CategoryCreate(BaseModel):
    name: str = Field(min_length=1,max_length=50)
    description: str | None = None
    parent_category_id: int | None = None
    seo_keyword: str | None = None
    meta_title: str | None = None
    meta_description: str | None = None
    meta_keywords: str | None = None

    image_url: str | None = None
    status: int = 1

    @field_validator("parent_category_id")
    @classmethod
    def validate_parent(cls, value: int | None):
        if value is not None and value < 0:
            raise ValueError("parent_category_id must be a non-negative integer")
        return value

class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    description: str | None = None
    parent_category_id: int | None = None
    seo_keyword: str | None = None
    meta_title: str | None = None
    meta_description: str | None = None
    meta_keywords: str | None = None
    image_url: str | None = None
    status: int | None = None

    @field_validator("parent_category_id")
    @classmethod
    def validate_parent(cls, value: int):
        if value is not None and value < 0:
            raise ValueError("parent_category_id must be a non-negative integer")
        return value

class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    parent_category_id: int | None 
    seo_keyword: str | None
    meta_title: str | None
    meta_description: str | None
    meta_keywords: str | None   

    image_url: str | None
    status: int
    date_added: datetime
    date_modified: datetime

class CategoryListItem(BaseModel):
    id: int
    name: str
    status: int

class CategoryListResponce(BaseModel):
    items: list[CategoryListItem]
    total: int
    page: int
    limit: int
    pages: int