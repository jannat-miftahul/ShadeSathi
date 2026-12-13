from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import SessionDep
from app.modules.catalog.models import Category, Product
from app.modules.catalog.schemas import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(prefix="/api/products", tags=["products"])


async def flush_product(session: AsyncSession) -> None:
    try:
        await session.flush()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this slug already exists.",
        ) from error


@router.get("", response_model=list[ProductRead])
async def list_products(
    session: SessionDep,
    search: str | None = Query(default=None, max_length=255),
    category: Category | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[Product]:
    statement = select(Product).order_by(Product.name).limit(limit).offset(offset)
    if search:
        term = f"%{search}%"
        statement = statement.where(
            Product.name.ilike(term)
            | Product.brand.ilike(term)
            | Product.slug.ilike(term)
        )
    if category is not None:
        statement = statement.where(Product.category == category)

    result = await session.scalars(statement)
    return list(result.all())


@router.get("/{product_id}", response_model=ProductRead)
async def get_product(product_id: UUID, session: SessionDep) -> Product:
    product = await session.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
        )
    return product


@router.post(
    "", response_model=ProductRead, status_code=status.HTTP_201_CREATED
)
async def create_product(
    payload: ProductCreate, session: SessionDep
) -> Product:
    product = Product(**payload.model_dump())
    session.add(product)
    await flush_product(session)
    await session.refresh(product)
    return product


@router.put("/{product_id}", response_model=ProductRead)
async def update_product(
    product_id: UUID, payload: ProductUpdate, session: SessionDep
) -> Product:
    product = await session.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
        )

    for field, value in payload.model_dump().items():
        setattr(product, field, value)
    await flush_product(session)
    await session.refresh(product)
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: UUID, session: SessionDep) -> Response:
    product = await session.get(Product, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
        )
    await session.delete(product)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
