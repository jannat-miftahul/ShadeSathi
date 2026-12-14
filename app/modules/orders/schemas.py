from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.modules.orders.models import OrderStatus


class OrderItemCreate(BaseModel):
    product_id: UUID
    quantity: int = Field(ge=1, le=50)


class OrderCreate(BaseModel):
    delivery_address: str = Field(min_length=8, max_length=500)
    items: list[OrderItemCreate] = Field(min_length=1, max_length=20)


class OrderItemRead(BaseModel):
    product_id: UUID
    quantity: int
    unit_price: Decimal
    model_config = ConfigDict(from_attributes=True)


class OrderRead(BaseModel):
    id: UUID
    customer_id: UUID
    status: OrderStatus
    total: Decimal
    delivery_address: str
    created_at: datetime
    items: list[OrderItemRead]
    model_config = ConfigDict(from_attributes=True)


class StatusUpdate(BaseModel):
    status: OrderStatus
