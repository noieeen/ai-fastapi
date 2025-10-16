from functools import lru_cache

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from app.core.config import get_settings


@lru_cache
def get_qdrant_client() -> QdrantClient:
    """Return a configured Qdrant client."""
    settings = get_settings()
    return QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)


def ensure_collection(collection_name: str | None = None) -> None:
    """Create the default collection when it does not exist."""
    settings = get_settings()
    client = get_qdrant_client()
    target_collection = collection_name or settings.qdrant_collection

    collections = client.get_collections()
    collection_names = {collection.name for collection in collections.collections or []}
    if target_collection in collection_names:
        return

    vector_params = VectorParams(
        size=settings.qdrant_vector_size,
        distance=Distance.COSINE,
    )
    client.create_collection(collection_name=target_collection, vectors_config=vector_params)


__all__ = ["get_qdrant_client", "ensure_collection"]
