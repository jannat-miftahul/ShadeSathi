from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import Conflict, Unauthorized
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.auth.schemas import LoginRequest, RegisterRequest
from app.modules.users.models import User


async def register(session: AsyncSession, payload: RegisterRequest) -> User:
    user = User(email=payload.email.lower(), password_hash=hash_password(payload.password), full_name=payload.full_name, role="customer")
    session.add(user)
    try:
        await session.flush()
    except IntegrityError as exc:
        raise Conflict("An account with that email already exists.") from exc
    return user


async def login(session: AsyncSession, payload: LoginRequest) -> tuple[str, User]:
    user = await session.scalar(select(User).where(User.email == payload.email.lower()))
    if user is None or not verify_password(payload.password, user.password_hash) or not user.is_active:
        raise Unauthorized("Invalid email or password.")
    return create_access_token(user.id), user
