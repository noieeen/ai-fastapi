# AI FastAPI Assistant

This project scaffolds an AI chat assistant and multi-agent orchestration service built with FastAPI and LangGraph. The focus of this iteration is establishing the project structure and wiring the core infrastructure providers (Azure OpenAI, Redis, and Qdrant).

## Project layout

```
app/
  api/
    __init__.py           # FastAPI router aggregation
    dependencies.py       # Dependency providers for services
    routes/
      chat.py             # REST endpoint for chat completions
  agents/
    base.py               # Agent interface
    planner.py            # Task planner agent
    retriever.py          # Qdrant-backed retrieval agent
    responder.py          # Final response agent
  core/
    config.py             # Centralised application settings
  graph/
    builder.py            # LangGraph compilation helpers
    state.py              # Shared state passed between nodes
  infrastructure/
    azure_openai.py       # Azure OpenAI chat & embedding clients
    qdrant.py             # Qdrant client and collection bootstrap
    redis.py              # Redis client lifecycle helpers
  schemas/
    chat.py               # Pydantic models for API I/O
  services/
    conversation.py       # High-level chat orchestration service
  __init__.py
  main.py                 # FastAPI application entry-point
```

## Configuration

Runtime configuration is sourced from environment variables (prefixed with `AI_`). Create a `.env` file at the project root:

```
AI_ENV=local
AI_AZURE_OPENAI_ENDPOINT=https://<your-resource-name>.openai.azure.com/
AI_AZURE_OPENAI_API_KEY=<azure-openai-key>
AI_AZURE_OPENAI_API_VERSION=2024-02-15-preview
AI_AZURE_OPENAI_CHAT_DEPLOYMENT=<chat-deployment-name>
AI_AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT=<embedding-deployment-name>
AI_REDIS_URL=redis://localhost:6379/0
AI_QDRANT_URL=http://localhost:6333
AI_QDRANT_API_KEY=<optional-qdrant-key>
AI_QDRANT_COLLECTION=assistant_memory
```

## Running the application

Install dependencies and launch the FastAPI server:

```bash
uv sync
uv run fastapi dev app/main.py
```

Ensure supporting services are running locally or reachable via their configured URLs:

- Redis for session state persistence
- Qdrant for vector search and retrieval
- Azure OpenAI (chat + embeddings deployments)

### API surface

- `POST /chat` — run the full workflow and return the final assistant reply with accumulated plan/context.
- `POST /chat/stream` — server-sent events stream delivering plan, context, and assistant deltas for friendly UX.

## Next steps

- Seed Qdrant with domain documents and embeddings
- Extend the agent graph with tool-specific nodes as needed
- Add end-to-end tests covering the chat workflow
