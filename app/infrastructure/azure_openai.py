from functools import lru_cache

from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings

from app.core.config import get_settings


@lru_cache
def get_chat_llm() -> AzureChatOpenAI:
    """Return a configured Azure OpenAI chat model."""
    settings = get_settings()
    return AzureChatOpenAI(
        api_key=settings.azure_openai_api_key,
        azure_endpoint=settings.azure_openai_endpoint,
        azure_deployment=settings.azure_openai_chat_deployment,
        api_version=settings.azure_openai_api_version,
        temperature=0.2,
        max_output_tokens=1024,
    )


@lru_cache
def get_embeddings() -> AzureOpenAIEmbeddings:
    """Return an embedding model backed by Azure OpenAI."""
    settings = get_settings()
    if not settings.azure_openai_embeddings_deployment:
        raise RuntimeError(
            "AI_AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT must be set to enable retrieval."
        )
    return AzureOpenAIEmbeddings(
        api_key=settings.azure_openai_api_key,
        azure_endpoint=settings.azure_openai_endpoint,
        azure_deployment=settings.azure_openai_embeddings_deployment,
        api_version=settings.azure_openai_api_version,
    )


__all__ = ["get_chat_llm", "get_embeddings"]
