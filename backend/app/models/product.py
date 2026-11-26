from sqlalchemy import String, Float, Integer, DateTime, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.db import Base
from datetime import datetime
from app.models.enums.status import Status

class Product(Base):
    __tablename__ = "product"

    product_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(70))
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    seo_keyword: Mapped[str | None] = mapped_column(String(100), nullable=True)
    meta_title: Mapped[str | None] = mapped_column(String(100), nullable=True)
    meta_description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    meta_keywords: Mapped[str | None] = mapped_column(String(255), nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[Status] = mapped_column(
        Enum(Status,values_callable=lambda x: [e.name for e in x], name="status_enum"),
        default=Status.Disabled
    )
    date_added: Mapped[datetime] = mapped_column(DateTime)
    date_modified: Mapped[datetime] = mapped_column(DateTime)
    price: Mapped[float] = mapped_column(Float, default=0.0)
    model: Mapped[str | None] = mapped_column(String(70), nullable=True)
    manufacturer_id: Mapped[int | None] = mapped_column(Integer, nullable=True, default=0)
    rating: Mapped[float] = mapped_column(Float, default=0.0)
    viewed: Mapped[int] = mapped_column(Integer, default=0)

    images: Mapped[list["ProductImage"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    attributes: Mapped[list["ProductAttribute"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    categories: Mapped[list["ProductCategory"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
        passive_deletes=True
    )