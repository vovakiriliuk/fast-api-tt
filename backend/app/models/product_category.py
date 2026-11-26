from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.db import Base

class ProductCategory(Base):
    __tablename__ = "product_category"
    __table_args__ = (UniqueConstraint(
        "product_id","category_id",name="unique_prod_category"
    ),)

    product_category_id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("product.product_id",ondelete="CASCADE"))
    category_id: Mapped[int] = mapped_column(ForeignKey("category.id",ondelete="CASCADE"))

    product: Mapped["Product"] = relationship(back_populates="categories")
    category: Mapped["Category"] = relationship(back_populates="product_links")