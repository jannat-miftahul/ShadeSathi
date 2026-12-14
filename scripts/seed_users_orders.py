"""Idempotently seed demo admin, customers and realistic historical orders."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from app.core.security import hash_password
from app.db.session import SessionLocal, engine
from app.modules.catalog.models import Product
from app.modules.orders.models import Order, OrderItem, OrderStatus
from app.modules.users.models import User

PASSWORD = "ShadeSathiDemo!26"
CUSTOMERS = [
    ("admin@shadesathi.demo", "Nusrat Jahan", "admin"),
    ("farhana@shadesathi.demo", "Farhana Akter", "customer"),
    ("sadia@shadesathi.demo", "Sadia Rahman", "customer"),
    ("tanvir@shadesathi.demo", "Tanvir Hossain", "customer"),
    ("mehjabin@shadesathi.demo", "Mehjabin Chowdhury", "customer"),
    ("ruma@shadesathi.demo", "Ruma Sultana", "customer"),
    ("arif@shadesathi.demo", "Arif Mahmud", "customer"),
]
ADDRESSES = [
    "House 18, Road 4, Dhanmondi, Dhaka",
    "Flat 3B, GEC Circle, Chattogram",
    "House 7, Zindabazar, Sylhet",
    "Road 12, Uttara, Dhaka",
    "Housing Estate, Khulna",
    "College Road, Rajshahi",
]
STATUSES = list(OrderStatus)


async def main() -> None:
    async with SessionLocal() as session:
        for email, name, role in CUSTOMERS:
            await session.execute(insert(User).values(email=email, full_name=name, role=role,
                password_hash=hash_password(PASSWORD), is_active=True).on_conflict_do_nothing(index_elements=["email"]))
        await session.commit()
        existing = await session.scalar(select(func.count()).select_from(Order))
        if not existing:
            users = list((await session.scalars(select(User).where(User.role == "customer").order_by(User.email))).all())
            products = list((await session.scalars(select(Product).where(Product.is_active.is_(True)).order_by(Product.created_at))).all())
            if not users or not products:
                raise RuntimeError("Seed products before seeding orders.")
            for number in range(15):
                product = products[number % len(products)]
                qty = number % 2 + 1
                order = Order(customer_id=users[number % len(users)].id, status=STATUSES[number % len(STATUSES)],
                    total=product.price * qty, delivery_address=ADDRESSES[number % len(ADDRESSES)])
                order.items = [OrderItem(product_id=product.id, quantity=qty, unit_price=product.price)]
                session.add(order)
            await session.commit()
    await engine.dispose()
    print("Seeded demo accounts (" + str(len(CUSTOMERS)) + ") and up to 15 historical orders.")


if __name__ == "__main__":
    asyncio.run(main())
