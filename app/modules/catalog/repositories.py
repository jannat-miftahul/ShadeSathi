from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.catalog.models import Category, Product


async def list_products(session: AsyncSession, *, search: str | None = None, category: Category | None = None,
                        brand: str | None = None, min_price: float | None = None,
                        max_price: float | None = None, skin_type: str | None = None,
                        in_stock: bool | None = None, limit: int = 50, offset: int = 0) -> list[Product]:
    query = select(Product).where(Product.is_active.is_(True), Product.specs.has_key("skin_type")).order_by(Product.name)
    if search:
        query = query.where(Product.name.ilike(f"%{search}%"))
    if category:
        query = query.where(Product.category == category)
    if brand:
        query = query.where(Product.brand.ilike(f"%{brand}%"))
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)
    if in_stock is not None:
        query = query.where((Product.stock > 0) if in_stock else (Product.stock == 0))
    if skin_type:
        query = query.where(Product.specs["skin_type"].as_string().in_([skin_type, "all"]))
    return list((await session.scalars(query.limit(limit).offset(offset))).all())
