# Chat API Specification

This document describes the backend contract for consumers (web, mobile, other services) interacting with the AI assistant. All requests are scoped to a tenant-independent session identifier supplied by the client.

## Base URL

```
http(s)://<host>/
```

All payloads are JSON encoded in UTF-8 unless stated otherwise.

## Authentication

The current scaffold does not enforce authentication. Downstream implementers should add standard transport-level security (TLS) and plug in their preferred auth once available.

## Models

### ChatRequest

```json
{
  "session_id": "string",
  "message": "string",
  "metadata": { "key": "value" }
}
```

- `session_id` — caller-supplied identifier used to load/store conversation state in Redis.
- `message` — latest user utterance.
- `metadata` — optional arbitrary KV payload forwarded to agents (reserved for future use).

### ChatResponse

```json
{
  "session_id": "string",
  "messages": [
    { "role": "system|user|assistant", "content": "string" }
  ],
  "tasks": ["string"],
  "context": ["string"]
}
```

`messages` are returned in chronological order including the system prompt and the latest assistant reply.

## REST Endpoints

### POST /chat

Execute the LangGraph workflow and return the fully materialised response.

**Request** — `ChatRequest`

**Response** — `ChatResponse`

**Status codes**

- `200` on success
- `400` if the request payload is invalid
- `500` for unhandled server errors

### POST /chat/stream

Produce a Server-Sent Events (SSE) stream describing workflow progress and the final assistant reply. Each event is formatted as:

```
event: <event-name>
data: <json-encoded-payload>

```

**Request** — `ChatRequest`

**Media type** — `text/event-stream`

**Event types**

| Event                | Payload schema                                                 | Description                                      |
|----------------------|----------------------------------------------------------------|--------------------------------------------------|
| `status`             | `{ "stage": "started" }`                                      | Emitted immediately after request acceptance.   |
| `plan`               | `{ "tasks": ["string", ...] }`                               | Task decomposition from the planner agent.      |
| `context`            | `{ "chunks": ["string", ...] }`                              | Retrieved knowledge snippets from Qdrant.       |
| `assistant_message`  | `{ "content": "string" }`                                   | Final assistant reply (may be followed by more).|
| `completed`          | `{ "tasks": [...], "context": [...] }`                      | Terminal event confirming persistence.          |
| `error`              | `{ "message": "string" }`                                   | Terminal error event if processing fails.       |

Clients should treat the stream as completed when the connection closes or an `event: completed` / `event: error` is received.

**Example stream**

```
POST /chat/stream HTTP/1.1
Accept: text/event-stream
Content-Type: application/json

-- response --
event: status
data: {"stage": "started"}

event: plan
data: {"tasks": ["1. Inspect inventory", "2. Draft response"]}

event: context
data: {"chunks": ["Warehouse levels updated today"]}

event: assistant_message
data: {"content": "We have 250 units available and can ship tomorrow."}

event: completed
data: {"tasks": ["1. Inspect inventory", "2. Draft response"], "context": ["Warehouse levels updated today"]}
```

## Client Responsibilities

- Reuse `session_id` to maintain continuity; create a new UUID per conversation thread.
- Display planner and context events opportunistically (e.g., surface plan steps, show citations).
- Consider retry/backoff on network failures; the backend is idempotent with the same payload.
- Close the stream when `completed` or `error` arrives to free network resources.

## Future Extensions

- Streaming of token-level deltas using incremental LLM outputs.
- WebSocket transport for bidirectional agent control.
- Authenticated multi-tenant segregation for enterprise deployments.
