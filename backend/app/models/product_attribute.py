from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.db import Base

class ProductAttribute(Base):
    __tablename__ = "product_attribute"

    product_attribute_id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("product.product_id",ondelete="CASCADE"))
    group_name: Mapped[str | None] = mapped_column(String(70))
    name: Mapped[str | None] = mapped_column(String(70))
    value: Mapped[str | None] = mapped_column(String(255))
    sort_order: Mapped[int | None] = mapped_column(Integer, default = 0)

    product: Mapped["Product"] = relationship(back_populates="attributes")