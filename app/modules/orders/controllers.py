from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import SessionDep
from app.modules.auth.dependencies import get_current_user, require_admin
from app.modules.orders.models import Order
from app.modules.orders.repositories import list_orders
from app.modules.orders.schemas import OrderCreate, OrderRead, StatusUpdate
from app.modules.orders.services import create_order, get_order, update_status
from app.modules.users.models import User

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create(payload: OrderCreate, session: SessionDep, user: Annotated[User, Depends(get_current_user)]) -> Order:
    return await create_order(session, user.id, payload)


@router.get("", response_model=list[OrderRead])
async def list_all(session: SessionDep, user: Annotated[User, Depends(get_current_user)]) -> list[Order]:
    return await list_orders(session, None if user.role == "admin" else user.id)


@router.get("/{order_id}", response_model=OrderRead)
async def detail(order_id: UUID, session: SessionDep, user: Annotated[User, Depends(get_current_user)]) -> Order:
    return await get_order(session, order_id, user.id, user.role == "admin")


@router.patch("/{order_id}/status", response_model=OrderRead)
async def status_update(order_id: UUID, payload: StatusUpdate, session: SessionDep,
                        _: Annotated[User, Depends(require_admin)], user: Annotated[User, Depends(get_current_user)]) -> Order:
    order = await get_order(session, order_id, user.id, True)
    return await update_status(session, order, payload.status)
