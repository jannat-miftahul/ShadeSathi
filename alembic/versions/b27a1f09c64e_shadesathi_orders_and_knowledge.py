"""Adapt catalog and add orders and RAG knowledge."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision: str = "b27a1f09c64e"
down_revision: str | Sequence[str] | None = "a49f09063bf4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public")
    op.alter_column("users", "password", new_column_name="password_hash")
    op.add_column("users", sa.Column("full_name", sa.String(200), nullable=False, server_default="Demo Seller"))
    op.add_column("users", sa.Column("role", sa.String(20), nullable=False, server_default="customer"))
    op.alter_column("users", "full_name", server_default=None)
    op.alter_column("users", "role", server_default=None)

    op.alter_column("products", "warrenty_months", new_column_name="shelf_life_months")
    op.alter_column("products", "shelf_life_months", server_default="24")
    op.execute("UPDATE products SET category = CASE category WHEN 'phone' THEN 'foundation' WHEN 'laptop' THEN 'skincare' WHEN 'tablet' THEN 'eye' WHEN 'accessories' THEN 'lipstick' ELSE category END")

    op.create_table(
        "orders",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("customer_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("total", sa.Numeric(10, 2), nullable=False),
        sa.Column("delivery_address", sa.String(500), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["customer_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_orders_customer_id", "orders", ["customer_id"])
    op.create_table(
        "order_items",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("order_id", sa.Uuid(), nullable=False),
        sa.Column("product_id", sa.Uuid(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(10, 2), nullable=False),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "knowledge_chunks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("source_title", sa.String(255), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(384), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("knowledge_chunks")
    op.drop_table("order_items")
    op.drop_index("ix_orders_customer_id", table_name="orders")
    op.drop_table("orders")
    op.alter_column("products", "shelf_life_months", new_column_name="warrenty_months")
    op.alter_column("users", "password_hash", new_column_name="password")
    op.drop_column("users", "role")
    op.drop_column("users", "full_name")
