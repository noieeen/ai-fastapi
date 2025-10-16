from __future__ import annotations

from typing import List, MutableMapping, TypedDict

from langchain_core.messages import BaseMessage, SystemMessage

from app.core.config import get_settings


class ConversationState(TypedDict):
    """Shared state that flows between LangGraph nodes."""

    messages: List[BaseMessage]
    tasks: List[str]
    context: List[str]


def new_conversation_state() -> ConversationState:
    """Create the initial conversation state with the system prompt."""
    settings = get_settings()
    return ConversationState(
        messages=[SystemMessage(content=settings.default_system_prompt)],
        tasks=[],
        context=[],
    )


def append_message(state: MutableMapping[str, object], message: BaseMessage) -> None:
    """Append a message to the conversation state in-place."""
    state["messages"].append(message)


__all__ = ["ConversationState", "new_conversation_state", "append_message"]
