from functools import lru_cache

from app.graph.builder import build_conversation_graph
from app.infrastructure.redis import get_redis_client
from app.services.conversation import ConversationService


@lru_cache
def _conversation_graph():
    return build_conversation_graph()


async def get_conversation_service() -> ConversationService:
    redis = await get_redis_client()
    return ConversationService(redis_client=redis, graph=_conversation_graph())


__all__ = ["get_conversation_service"]
