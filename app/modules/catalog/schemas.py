from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.modules.catalog.models import Category


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    slug: str = Field(min_length=1, max_length=255)
    brand: str = Field(min_length=1, max_length=255)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    stock: int = Field(ge=0)
    description: str = ""
    specs: dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True
    warrenty_months: int = Field(default=12, ge=0)
    category: Category


class ProductUpdate(ProductCreate):
    pass


class ProductRead(ProductCreate):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
