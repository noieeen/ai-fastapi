import json
from typing import Any, Dict, List

from langchain_core.messages import BaseMessage, HumanMessage, message_to_dict, messages_from_dict
from langgraph.graph.state import CompiledStateGraph
from redis.asyncio import Redis

from app.graph.state import ConversationState, new_conversation_state
from app.schemas.chat import ChatMessage, ChatRequest, ChatResponse

SESSION_PREFIX = "chat:session:"


class ConversationService:
    """High-level orchestrator for multi-agent chat sessions."""

    def __init__(self, redis_client: Redis, graph: CompiledStateGraph) -> None:
        self._redis = redis_client
        self._graph = graph

    async def handle_request(self, chat: ChatRequest) -> ChatResponse:
        state = await self._load_state(chat.session_id)
        state["messages"].append(HumanMessage(content=chat.message))

        result_state: ConversationState = await self._graph.ainvoke(state)
        await self._save_state(chat.session_id, result_state)

        return ChatResponse(
            session_id=chat.session_id,
            messages=[_to_chat_message(message) for message in result_state["messages"]],
            tasks=list(result_state["tasks"]),
            context=list(result_state["context"]),
        )

    async def _load_state(self, session_id: str) -> ConversationState:
        key = SESSION_PREFIX + session_id
        raw_state = await self._redis.get(key)
        if raw_state is None:
            return new_conversation_state()

        payload: Dict[str, Any] = json.loads(raw_state)
        messages: List[BaseMessage] = list(messages_from_dict(payload.get("messages", [])))
        if not messages:
            messages = new_conversation_state()["messages"]

        tasks = list(payload.get("tasks", []))
        context = list(payload.get("context", []))

        return ConversationState(
            messages=messages,
            tasks=tasks,
            context=context,
        )

    async def _save_state(self, session_id: str, state: ConversationState) -> None:
        key = SESSION_PREFIX + session_id
        payload = {
            "messages": [message_to_dict(message) for message in state["messages"]],
            "tasks": list(state["tasks"]),
            "context": list(state["context"]),
        }
        await self._redis.set(key, json.dumps(payload))


def _to_chat_message(message: BaseMessage) -> ChatMessage:
    return ChatMessage(role=message.type, content=str(message.content))


__all__ = ["ConversationService"]
