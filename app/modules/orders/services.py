from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import Conflict, Forbidden, NotFound
from app.modules.catalog.models import Product
from app.modules.orders.models import Order, OrderItem, OrderStatus
from app.modules.orders.schemas import OrderCreate


async def create_order(session: AsyncSession, customer_id: UUID, payload: OrderCreate) -> Order:
    totals = Decimal("0.00")
    lines = []
    for request in payload.items:
        product = await session.scalar(select(Product).where(Product.id == request.product_id).with_for_update())
        if product is None or not product.is_active:
            raise NotFound("A requested product was not found.")
        if product.stock < request.quantity:
            raise Conflict(f"Insufficient stock for {product.name}.")
        product.stock -= request.quantity
        totals += product.price * request.quantity
        lines.append((product, request.quantity))
    order = Order(customer_id=customer_id, status=OrderStatus.PENDING, total=totals, delivery_address=payload.delivery_address)
    order.items = [OrderItem(product_id=product.id, quantity=count, unit_price=product.price) for product, count in lines]
    session.add(order)
    await session.flush()
    await session.refresh(order, attribute_names=["items"])
    return order


async def get_order(session: AsyncSession, order_id: UUID, customer_id: UUID, is_admin: bool) -> Order:
    order = await session.scalar(select(Order).options(selectinload(Order.items)).where(Order.id == order_id))
    if order is None:
        raise NotFound("Order not found.")
    if not is_admin and order.customer_id != customer_id:
        raise Forbidden("You cannot access this order.")
    return order


async def update_status(session: AsyncSession, order: Order, status: OrderStatus) -> Order:
    order.status = status
    await session.flush()
    return order
