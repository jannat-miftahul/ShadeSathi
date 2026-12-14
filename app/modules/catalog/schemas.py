from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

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
    shelf_life_months: int = Field(default=24, ge=0)
    category: Category

    @field_validator("specs")
    @classmethod
    def validate_beauty_specs(cls, value: dict[str, Any]) -> dict[str, Any]:
        required = {"skin_type", "shade", "undertone", "finish", "volume", "ingredients", "vegan"}
        if not required.issubset(value):
            raise ValueError("specs must include skin_type, shade, undertone, finish, volume, ingredients, and vegan")
        if value["skin_type"] not in {"oily", "dry", "combination", "normal", "all"}:
            raise ValueError("skin_type must be oily, dry, combination, normal, or all")
        if not isinstance(value["ingredients"], list) or not isinstance(value["vegan"], bool):
            raise ValueError("ingredients must be a list and vegan must be a boolean")
        return value


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    slug: str | None = Field(default=None, min_length=1, max_length=255)
    brand: str | None = Field(default=None, min_length=1, max_length=255)
    price: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    stock: int | None = Field(default=None, ge=0)
    description: str | None = None
    specs: dict[str, Any] | None = None
    is_active: bool | None = None
    shelf_life_months: int | None = Field(default=None, ge=0)
    category: Category | None = None


class ProductRead(ProductCreate):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
