from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    env: str = Field(default="local", description="Deployment environment name")

    azure_openai_endpoint: str = Field(
        default="http://localhost:8000",
        description="Azure OpenAI endpoint URL",
    )
    azure_openai_api_key: str = Field(default="changeme", description="Azure OpenAI API key")
    azure_openai_api_version: str = Field(
        default="2024-02-15-preview",
        description="Azure OpenAI API version",
    )
    azure_openai_chat_deployment: str = Field(
        default="gpt-4o",
        description="Deployment name for chat completions",
    )
    azure_openai_embeddings_deployment: Optional[str] = Field(
        default=None,
        description="Deployment name for embeddings. Optional but required for retrieval.",
    )

    redis_url: str = Field(default="redis://localhost:6379/0", description="Redis connection URL")

    qdrant_url: str = Field(default="http://localhost:6333", description="Qdrant service URL")
    qdrant_api_key: Optional[str] = Field(default=None, description="Qdrant API key if required")
    qdrant_collection: str = Field(
        default="assistant_memory",
        description="Default Qdrant collection used for conversational memory",
    )
    qdrant_vector_size: int = Field(
        default=1536,
        description="Dimensionality of stored embeddings. Must match the embedding model.",
    )

    default_system_prompt: str = Field(
        default=(
            "You are an AI assistant that collaborates with specialist agents to answer user "
            "questions. Coordinate with the available tools and return concise, actionable outputs."
        ),
        description="System prompt injected at the beginning of every conversation.",
    )

    model_config = SettingsConfigDict(env_file=".env", env_prefix="AI_", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()


__all__ = ["Settings", "get_settings"]
