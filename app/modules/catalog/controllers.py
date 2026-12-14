from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import SessionDep
from app.modules.auth.dependencies import require_admin
from app.modules.catalog.models import Category, Product
from app.modules.catalog.schemas import ProductCreate, ProductRead, ProductUpdate
from app.modules.catalog.repositories import list_products as query_products
from app.modules.catalog.services import delete_product as remove_product, get_product, save_product
from app.modules.users.models import User

router = APIRouter(prefix="/products", tags=["products"])
admin_router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("", response_model=list[ProductRead])
async def list_products(session: SessionDep, search: str | None = Query(None, max_length=100),
                        category: Category | None = None, brand: str | None = None,
                        min_price: float | None = Query(None, ge=0), max_price: float | None = Query(None, ge=0),
                        skin_type: str | None = None, in_stock: bool | None = None,
                        limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)) -> list[Product]:
    return await query_products(session, search=search, category=category, brand=brand,
                                min_price=min_price, max_price=max_price, skin_type=skin_type,
                                in_stock=in_stock, limit=limit, offset=offset)


@router.get("/{product_id}", response_model=ProductRead)
async def product_detail(product_id: UUID, session: SessionDep) -> Product:
    return await get_product(session, product_id)


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
async def create_product(payload: ProductCreate, session: SessionDep,
                         _: Annotated[User, Depends(require_admin)]) -> Product:
    return await save_product(session, payload.model_dump())


@router.patch("/{product_id}", response_model=ProductRead)
@router.put("/{product_id}", response_model=ProductRead, include_in_schema=False)
async def update_product(product_id: UUID, payload: ProductUpdate, session: SessionDep,
                         _: Annotated[User, Depends(require_admin)]) -> Product:
    product = await get_product(session, product_id)
    return await save_product(session, payload.model_dump(exclude_unset=True), product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: UUID, session: SessionDep,
                         _: Annotated[User, Depends(require_admin)]) -> Response:
    product = await get_product(session, product_id)
    await remove_product(session, product)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@admin_router.get("/low-stock", response_model=list[ProductRead])
async def low_stock(_: Annotated[User, Depends(require_admin)], session: SessionDep,
                    threshold: int = Query(5, ge=0, le=100)) -> list[Product]:
    return list((await session.scalars(select(Product).where(Product.is_active.is_(True), Product.specs.has_key("skin_type"), Product.stock <= threshold).order_by(Product.stock))).all())
