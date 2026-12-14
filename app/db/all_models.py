"""Import all models here."""

from app.modules.catalog.models import Product  # noqa: F401
from app.modules.orders.models import Order, OrderItem  # noqa: F401
from app.modules.knowledge.models import KnowledgeChunk  # noqa: F401
from app.modules.users.models import User  # noqa: F401
