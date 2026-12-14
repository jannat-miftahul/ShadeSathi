import asyncio
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.exceptions import Conflict, Forbidden, NotFound, Unauthorized
from app.core.security import hash_password
from app.modules.auth.schemas import LoginRequest
from app.modules.auth.services import login
from app.modules.auth.dependencies import require_admin
from app.modules.catalog.models import Category, Product
from app.modules.orders.schemas import OrderCreate, OrderItemCreate
from app.modules.orders.services import create_order, get_order
from app.modules.catalog.services import get_product, save_product
from sqlalchemy.exc import IntegrityError


class LoginSession:
    def __init__(self, user):
        self.user = user

    async def scalar(self, _query):
        return self.user


def test_wrong_email_and_wrong_password_return_same_error():
    stored_user = SimpleNamespace(password_hash=hash_password("correct-password"), is_active=True)
    messages = []
    for session, email, password in (
        (LoginSession(None), "missing@example.com", "bad-password"),
        (LoginSession(stored_user), "known@example.com", "bad-password"),
    ):
        with pytest.raises(Unauthorized) as error:
            asyncio.run(login(session, LoginRequest(email=email, password=password)))
        messages.append(str(error.value))
    assert messages == ["Invalid email or password."] * 2


def test_customer_cannot_use_admin_dependency():
    with pytest.raises(Forbidden):
        require_admin(SimpleNamespace(role="customer"))


class OrderSession:
    def __init__(self, product):
        self.product = product
        self.added = []

    async def scalar(self, _query):
        return self.product

    def add(self, row):
        self.added.append(row)

    async def flush(self):
        pass


def test_order_with_insufficient_stock_is_conflict():
    product = Product(id=uuid4(), name="Demo Tint", slug="demo-tint", brand="Meghla Skin",
        category=Category.FOUNDATION, price=Decimal("900"), stock=1, is_active=True, specs={})
    payload = OrderCreate(delivery_address="12 Road, Dhaka", items=[OrderItemCreate(product_id=product.id, quantity=2)])
    with pytest.raises(Conflict, match="Insufficient stock"):
        asyncio.run(create_order(OrderSession(product), uuid4(), payload))


def test_customer_cannot_read_another_customers_order():
    owner_id, other_id, order_id = uuid4(), uuid4(), uuid4()
    order = SimpleNamespace(id=order_id, customer_id=owner_id)

    class Session:
        async def scalar(self, _query):
            return order

    with pytest.raises(Forbidden):
        asyncio.run(get_order(Session(), order_id, other_id, False))


class ProductSession:
    def __init__(self, *, existing=None, fail_flush=False):
        self.existing, self.fail_flush, self.added = existing, fail_flush, None

    async def scalar(self, _query):
        return self.existing

    def add(self, product):
        self.added = product

    async def flush(self):
        if self.fail_flush:
            raise IntegrityError("insert", {}, RuntimeError("unique violation"))

    async def refresh(self, _product):
        pass


def test_missing_product_returns_not_found():
    with pytest.raises(NotFound):
        asyncio.run(get_product(ProductSession(), uuid4()))


def test_duplicate_product_slug_returns_conflict():
    values = {"name":"Demo Tint","slug":"same-slug","brand":"Meghla Skin","category":Category.LIPSTICK,
        "price":Decimal("500"),"stock":2,"shelf_life_months":24,"description":"","specs":{
            "skin_type":"all","shade":"Rose","undertone":"neutral","finish":"satin","volume":"4 g",
            "ingredients":[],"vegan":True}}
    with pytest.raises(Conflict):
        asyncio.run(save_product(ProductSession(fail_flush=True), values))
