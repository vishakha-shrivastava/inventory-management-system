from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Category(Base):
    """Store product categories."""

    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)

    products = relationship("Product", back_populates="category")


class Product(Base):
    """Store product and available stock details."""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    sku = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)

    category_id = Column(Integer, ForeignKey("categories.id"))
    quantity = Column(Integer, default=0)
    min_stock_level = Column(Integer, default=5)
    unit_price = Column(Float, default=0)

    category = relationship("Category", back_populates="products")

    movements = relationship(
        "StockMovement",
        back_populates="product"
    )


class StockMovement(Base):
    """Maintain stock received and issued history."""

    __tablename__ = "stock_movements"

    id = Column(Integer, primary_key=True, index=True)

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )

    movement_type = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)

    before_quantity = Column(Integer, nullable=False)
    after_quantity = Column(Integer, nullable=False)

    note = Column(String, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    product = relationship(
        "Product",
        back_populates="movements"
    )