from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.orders.models import Order


async def list_orders(session: AsyncSession, customer_id: UUID | None = None) -> list[Order]:
    query = select(Order).options(selectinload(Order.items)).order_by(Order.created_at.desc())
    if customer_id is not None:
        query = query.where(Order.customer_id == customer_id)
    return list((await session.scalars(query)).all())
