from __future__ import annotations

from abc import ABC, abstractmethod

from app.graph.state import ConversationState


class Agent(ABC):
    """Base class for all LangGraph agents."""

    name: str
    description: str

    @abstractmethod
    async def __call__(self, state: ConversationState) -> ConversationState:
        """Process the current state and return the next state."""


__all__ = ["Agent"]
