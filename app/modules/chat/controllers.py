from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import SessionDep
from app.modules.auth.dependencies import get_current_user
from app.modules.chat.schemas import ChatRequest, ChatResponse
from app.modules.chat.services import chat
from app.modules.users.models import User

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest, session: SessionDep,
                        user: Annotated[User, Depends(get_current_user)]) -> ChatResponse:
    return await chat(session, user, [message.model_dump() for message in payload.messages])
