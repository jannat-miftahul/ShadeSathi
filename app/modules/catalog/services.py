from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import Conflict, NotFound
from app.modules.catalog.models import Product
from app.modules.catalog.repositories import list_products


async def get_product(session: AsyncSession, product_id) -> Product:
    item = await session.scalar(select(Product).where(Product.id == product_id, Product.specs.has_key("skin_type")))
    if item is None:
        raise NotFound("Product not found.")
    return item


async def save_product(session: AsyncSession, values: dict, product: Product | None = None) -> Product:
    item = product or Product(**values)
    if product:
        for key, value in values.items():
            setattr(item, key, value)
    session.add(item)
    try:
        await session.flush()
    except IntegrityError as exc:
        raise Conflict("A product with this slug already exists.") from exc
    await session.refresh(item)
    return item


async def delete_product(session: AsyncSession, product: Product) -> None:
    await session.delete(product)
