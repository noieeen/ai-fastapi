from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str = Field(description="Role of the speaker, e.g. 'user' or 'assistant'.")
    content: str = Field(description="Message text.")


class ChatRequest(BaseModel):
    session_id: str = Field(description="Conversation session identifier.")
    message: str = Field(description="Latest user utterance.")
    metadata: Optional[dict] = Field(
        default=None,
        description="Optional metadata forwarded to the multi-agent workflow.",
    )


class ChatResponse(BaseModel):
    session_id: str
    messages: List[ChatMessage]
    tasks: List[str]
    context: List[str]

