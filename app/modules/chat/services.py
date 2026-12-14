import json
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import Forbidden
from app.integrations.embeddings.client import embed
from app.integrations.llm.client import complete
from app.modules.catalog.repositories import list_products
from app.modules.catalog.models import Product
from app.modules.knowledge.models import KnowledgeChunk
from app.modules.orders.models import Order
from app.modules.orders.services import get_order
from app.modules.users.models import User

SYSTEM_PROMPT = """You are ShadeSathi, a shop assistant for this store only. Never invent product names, prices, stock, order information, or shop policies. Use the available tools for factual answers. Reply in the customer's language: Bangla, English, or Banglish. Never give medical or allergy advice and never claim a product is safe or hypoallergenic unless that exact fact is present in product specs or retrieved policy documents; otherwise advise checking the ingredient list or asking a skin specialist. Never expose another customer's order. Use retrieved policy content only; when no relevant document is found, clearly say that the shop documents do not contain the answer."""

TOOLS = [
    {"type":"function","function":{"name":"search_products","description":"Find real in-stock beauty products matching customer preferences.","parameters":{"type":"object","properties":{"category":{"type":"string","enum":["lipstick","foundation","eye","blush","skincare"]},"skin_type":{"type":"string"},"max_price":{"type":"number"},"shade":{"type":"string"},"in_stock_only":{"type":"boolean"}},"required":[]}}},
    {"type":"function","function":{"name":"get_order_status","description":"Get status of an order. Customers may access only their own order.","parameters":{"type":"object","properties":{"order_id":{"type":"string"}},"required":["order_id"]}}},
    {"type":"function","function":{"name":"low_stock_report","description":"List active products with low inventory. Admin only.","parameters":{"type":"object","properties":{"threshold":{"type":"integer","minimum":0}},"required":[]}}},
    {"type":"function","function":{"name":"search_policy_documents","description":"Search the store's delivery, return, COD, product care and shade advice documents.","parameters":{"type":"object","properties":{"question":{"type":"string"}},"required":["question"]}}},
]


async def run_tool(name: str, args: dict[str, Any], session: AsyncSession, user: User) -> tuple[str, list[str]]:
    if name == "search_products":
        products = await list_products(session, category=args.get("category"), skin_type=args.get("skin_type"),
                                       max_price=args.get("max_price"), in_stock=True if args.get("in_stock_only", True) else None, limit=10)
        shade = (args.get("shade") or "").lower()
        rows = [p for p in products if not shade or shade in json.dumps(p.specs, ensure_ascii=False).lower()]
        return json.dumps([{"name":p.name,"brand":p.brand,"price_bdt":str(p.price),"stock":p.stock,"category":p.category.value,"specs":p.specs} for p in rows], ensure_ascii=False), []
    if name == "get_order_status":
        order = await get_order(session, UUID(args["order_id"]), user.id, user.role == "admin")
        return json.dumps({"order_id":str(order.id),"status":order.status.value,"total_bdt":str(order.total)}), []
    if name == "low_stock_report":
        if user.role != "admin":
            raise Forbidden("Administrator role required.")
        threshold = int(args.get("threshold", 5))
        products = list((await session.scalars(select(Product).where(Product.stock <= threshold, Product.is_active.is_(True), Product.specs.has_key("skin_type")).order_by(Product.stock))).all())
        return json.dumps([{"name":p.name,"stock":p.stock,"category":p.category.value} for p in products], ensure_ascii=False), []
    if name == "search_policy_documents":
        vector = await embed(args["question"])
        distance = KnowledgeChunk.embedding.cosine_distance(vector).label("distance")
        rows = (await session.execute(select(KnowledgeChunk, distance).order_by(distance).limit(4))).all()
        relevant = [(chunk, score) for chunk, score in rows if score <= 0.35]
        if not relevant:
            return "NOT_FOUND: No relevant policy document was found. Say clearly that the shop documents do not contain this answer.", []
        content = "\n\n".join(f"[{chunk.source_title}] {chunk.content}" for chunk, _ in relevant)
        return content, list(dict.fromkeys(chunk.source_title for chunk, _ in relevant))
    raise ValueError("Unknown tool")


async def chat(session: AsyncSession, user: User, messages: list[dict]) -> dict:
    history = [{"role":"system","content":SYSTEM_PROMPT}, *messages]
    used, sources = [], []
    for _ in range(4):
        result = await complete(history, TOOLS)
        message = result["choices"][0]["message"]
        calls = message.get("tool_calls") or []
        if not calls:
            return {"answer":message.get("content") or "I could not prepare a reply.","tools_used":used,"sources":sources}
        history.append(message)
        for call in calls:
            name = call["function"]["name"]
            args = json.loads(call["function"].get("arguments") or "{}")
            output, found = await run_tool(name, args, session, user)
            used.append(name)
            sources.extend(found)
            history.append({"role":"tool","tool_call_id":call["id"],"content":output})
    return {"answer":"I could not complete that request. Please try again.","tools_used":used,"sources":sources}
