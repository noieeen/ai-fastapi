from __future__ import annotations

import asyncio
from typing import Any, List

from langchain_core.messages import HumanMessage

from app.agents.base import Agent
from app.graph.state import ConversationState
from app.infrastructure.azure_openai import get_embeddings
from app.infrastructure.qdrant import get_qdrant_client
from app.core.config import get_settings


class RetrievalAgent(Agent):
    """Fetch supporting documents from Qdrant based on the latest user request."""

    name = "retriever"
    description = "Retrieves background knowledge to ground the assistant responses."

    def __init__(self) -> None:
        self._embeddings = get_embeddings()
        self._qdrant = get_qdrant_client()
        self._settings = get_settings()

    async def __call__(self, state: ConversationState) -> ConversationState:
        latest_user = next(
            (message for message in reversed(state["messages"]) if isinstance(message, HumanMessage)),
            None,
        )
        if latest_user is None:
            return state

        query_vector = await asyncio.to_thread(self._embeddings.embed_query, latest_user.content)
        search_result = await asyncio.to_thread(
            self._qdrant.search,
            collection_name=self._settings.qdrant_collection,
            query_vector=query_vector,
            limit=3,
            with_payload=True,
        )

        context_chunks: List[str] = []
        for scored_point in search_result:
            payload: dict[str, Any] | None = scored_point.payload
            if not payload:
                continue
            text = payload.get("text")
            if isinstance(text, str):
                context_chunks.append(text)
        state["context"] = context_chunks
        return state


__all__ = ["RetrievalAgent"]
