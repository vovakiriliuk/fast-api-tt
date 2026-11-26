from sqlalchemy import String, ForeignKey, DateTime, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.db import Base
from datetime import datetime
from app.models.enums.status import Status

class Category(Base):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str | None] = mapped_column(String(50))
    description: Mapped[str | None] = mapped_column(String(255))
    parent_category_id: Mapped[int | None] = mapped_column(ForeignKey("category.id", ondelete="CASCADE"), nullable=True)
    seo_keyword: Mapped[str | None] = mapped_column(String(100))
    meta_title: Mapped[str | None] = mapped_column(String(100))
    meta_description: Mapped[str | None] = mapped_column(String(255))
    meta_keywords: Mapped[str | None] = mapped_column(String(255))
    image_url: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[Status] = mapped_column(Enum(Status,values_callable=lambda x: [e.name for e in x], name="status_enum"))
    date_added: Mapped[datetime] = mapped_column(DateTime)
    date_modified: Mapped[datetime] = mapped_column(DateTime)

    product_links: Mapped[list["ProductCategory"]] = relationship(
        back_populates="category",
        passive_deletes=True
    )