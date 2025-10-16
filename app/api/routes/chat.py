import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.api.dependencies import get_conversation_service
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.conversation import ConversationService

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def create_chat_completion(
    request: ChatRequest,
    service: ConversationService = Depends(get_conversation_service),
) -> ChatResponse:
    return await service.handle_request(request)


@router.post("/stream")
async def stream_chat_completion(
    request: ChatRequest,
    service: ConversationService = Depends(get_conversation_service),
):
    async def event_iterator():
        try:
            async for event, payload in service.astream_request(request):
                yield _format_sse(event, payload)
        except Exception as exc:  # pragma: no cover - streamed to client
            yield _format_sse("error", {"message": str(exc)})
            return

    headers = {
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "X-Accel-Buffering": "no",
    }
    return StreamingResponse(event_iterator(), media_type="text/event-stream", headers=headers)


def _format_sse(event: str, payload: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(payload)}\n\n"


__all__ = ["router"]
