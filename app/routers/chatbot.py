from fastapi import APIRouter, Depends, HTTPException

from app.core.security import verify_internal_api_key
from app.schemas.chatbot import ChatRequest, ChatResponse
from app.services.chatbot_service import send_message as send_message_service

router = APIRouter(
    prefix="/chatbot",
    tags=["chatbot"],
    dependencies=[Depends(verify_internal_api_key)],
)


@router.post("/message", response_model=ChatResponse)
async def send_message(request: ChatRequest) -> ChatResponse:
    try:
        return await send_message_service(request.message, request.history)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
