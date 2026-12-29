from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime


class CategoryCreate(BaseModel):
    """Validate category input."""

    name: str = Field(min_length=2, max_length=100)


class CategoryOut(BaseModel):
    """Return category details."""

    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class ProductCreate(BaseModel):
    """Validate new product details."""

    name: str = Field(min_length=2)
    sku: str = Field(min_length=2)
    description: Optional[str] = None

    category_id: int
    quantity: int = Field(default=0, ge=0)
    min_stock_level: int = Field(default=5, ge=0)
    unit_price: float = Field(default=0, ge=0)


class ProductUpdate(BaseModel):
    """Validate product update details."""

    name: Optional[str] = Field(default=None, min_length=2)
    sku: Optional[str] = Field(default=None, min_length=2)
    description: Optional[str] = None
    category_id: Optional[int] = None
    min_stock_level: Optional[int] = Field(default=None, ge=0)
    unit_price: Optional[float] = Field(default=None, ge=0)


class ProductOut(BaseModel):
    """Return product information."""

    id: int
    name: str
    sku: str
    description: Optional[str]
    category_id: int
    quantity: int
    min_stock_level: int
    unit_price: float

    model_config = ConfigDict(from_attributes=True)


class StockChange(BaseModel):
    """Validate stock IN and OUT requests."""

    product_id: int
    quantity: int = Field(gt=0)
    note: Optional[str] = None


class MovementOut(BaseModel):
    """Return stock movement history."""

    id: int
    product_id: int
    movement_type: str
    quantity: int
    before_quantity: int
    after_quantity: int
    note: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)