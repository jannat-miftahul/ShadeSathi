from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import SessionDep
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.schemas import LoginRequest, RegisterRequest, TokenRead, UserRead
from app.modules.auth.services import login, register
from app.modules.users.models import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register_endpoint(payload: RegisterRequest, session: SessionDep) -> User:
    return await register(session, payload)


@router.post("/login", response_model=TokenRead)
async def login_endpoint(payload: LoginRequest, session: SessionDep) -> TokenRead:
    token, user = await login(session, payload)
    return TokenRead(access_token=token, user=user)


@router.get("/me", response_model=UserRead)
async def me(user: Annotated[User, Depends(get_current_user)]) -> User:
    return user
