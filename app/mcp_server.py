"""ShadeSathi MCP tools, resource and prompt; HTTP is mounted at /mcp."""

import json

from mcp.server.fastmcp import FastMCP
from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.modules.catalog.models import Product
from app.modules.catalog.repositories import list_products

mcp = FastMCP("ShadeSathi", stateless_http=True, streamable_http_path="/")


@mcp.tool()
async def search_products(category: str | None = None, skin_type: str | None = None,
                          max_price: float | None = None, shade: str | None = None,
                          in_stock_only: bool = True) -> str:
    """Search the live beauty catalog by category, skin type, price, shade and stock."""
    async with SessionLocal() as session:
        products = await list_products(session, category=category, skin_type=skin_type,
                                       max_price=max_price, in_stock=True if in_stock_only else None, limit=12)
        needle = (shade or "").lower()
        found = [p for p in products if not needle or needle in json.dumps(p.specs, ensure_ascii=False).lower()]
        return json.dumps([{"name":p.name,"brand":p.brand,"price_bdt":str(p.price),"stock":p.stock,"specs":p.specs} for p in found], ensure_ascii=False)


@mcp.tool()
async def low_stock_report(threshold: int = 5) -> str:
    """List active products whose stock is at or below threshold."""
    async with SessionLocal() as session:
        rows = (await session.scalars(select(Product).where(Product.is_active.is_(True), Product.stock <= threshold).order_by(Product.stock))).all()
        return json.dumps([{"name":p.name,"stock":p.stock,"category":p.category.value} for p in rows], ensure_ascii=False)


@mcp.resource("shop://catalog/summary")
async def catalog_summary() -> str:
    """Live catalog totals by category and inventory status."""
    async with SessionLocal() as session:
        rows = (await session.execute(select(Product.category, func.count(), func.sum(Product.stock)).where(Product.specs.has_key("skin_type")).group_by(Product.category))).all()
        return json.dumps({"categories":[{"category":row[0].value,"products":row[1],"units":int(row[2] or 0)} for row in rows]})


@mcp.prompt()
def new_arrival_post(product_name: str, shade: str = "", price_bdt: str = "") -> str:
    """Draft a short Bangla Facebook post for a new catalog item."""
    return f"বাংলায় একটি সংক্ষিপ্ত, আকর্ষণীয় Facebook পোস্ট লিখুন। পণ্য: {product_name}; শেড: {shade or 'উল্লেখ নেই'}; দাম: {price_bdt or 'উল্লেখ নেই'} টাকা। অপ্রমাণিত দাবি করবেন না।"


if __name__ == "__main__":
    mcp.run()
