import json
from collections.abc import AsyncIterator
from typing import Any, Dict, List, Tuple

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    message_to_dict,
    messages_from_dict,
)
from langgraph.graph.state import CompiledStateGraph

from redis.asyncio import Redis

from app.agents import PlannerAgent, ResponderAgent, RetrievalAgent
from app.graph.state import ConversationState, new_conversation_state
from app.schemas.chat import ChatMessage, ChatRequest, ChatResponse

SESSION_PREFIX = "chat:session:"


class ConversationService:
    """High-level orchestrator for multi-agent chat sessions."""

    def __init__(
        self,
        redis_client: Redis,
        graph: CompiledStateGraph,
        *,
        planner: PlannerAgent | None = None,
        retriever: RetrievalAgent | None = None,
        responder: ResponderAgent | None = None,
    ) -> None:
        self._redis = redis_client
        self._graph = graph
        self._planner = planner or PlannerAgent()
        self._retriever = retriever or RetrievalAgent()
        self._responder = responder or ResponderAgent()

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

    async def astream_request(self, chat: ChatRequest) -> AsyncIterator[Tuple[str, Dict[str, Any]]]:
        """Yield Server-Sent Events for a chat request."""
        state = await self._load_state(chat.session_id)
        state["messages"].append(HumanMessage(content=chat.message))
        baseline_len = len(state["messages"])

        yield "status", {"stage": "started"}

        state = await self._planner(state)
        yield "plan", {"tasks": list(state["tasks"])}

        state = await self._retriever(state)
        yield "context", {"chunks": list(state["context"])}

        state = await self._responder(state)
        new_messages = state["messages"][baseline_len:]
        assistant_messages = [m for m in new_messages if isinstance(m, AIMessage)]
        if assistant_messages:
            yield "assistant_message", {"content": assistant_messages[-1].content}

        await self._save_state(chat.session_id, state)
        yield "completed", {"tasks": list(state["tasks"]), "context": list(state["context"])}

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
