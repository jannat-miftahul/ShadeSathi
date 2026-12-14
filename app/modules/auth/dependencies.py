from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select

from app.core.config import get_settings
from app.core.exceptions import Forbidden, Unauthorized
from app.db.session import SessionDep
from app.modules.users.models import User

bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    session: SessionDep,
) -> User:
    if credentials is None:
        raise Unauthorized("Invalid email or password.")
    try:
        payload = jwt.decode(credentials.credentials, get_settings().JWT_SECRET.get_secret_value(), algorithms=["HS256"])
        user_id = UUID(payload["sub"])
    except Exception as exc:
        raise Unauthorized("Invalid email or password.") from exc
    user = await session.scalar(select(User).where(User.id == user_id, User.is_active.is_(True)))
    if user is None:
        raise Unauthorized("Invalid email or password.")
    return user


def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != "admin":
        raise Forbidden("Administrator role required.")
    return user
