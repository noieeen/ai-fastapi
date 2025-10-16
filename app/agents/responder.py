from __future__ import annotations

from langchain_core.messages import AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.agents.base import Agent
from app.graph.state import ConversationState, append_message
from app.infrastructure.azure_openai import get_chat_llm


class ResponderAgent(Agent):
    """Compose the final answer for the user leveraging retrieved context."""

    name = "responder"
    description = "Synthesises plans, tool results, and context into user-facing replies."

    def __init__(self) -> None:
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    (
                        "You are the final response agent. Use the provided plan and context when "
                        "replying to the user. Cite context snippets when relevant and be concise."
                    ),
                ),
                MessagesPlaceholder("history"),
                (
                    "system",
                    "Plan:\n{plan}\n\nRetrieved Context:\n{context}",
                ),
                ("human", "{question}"),
            ]
        )
        self.chain = prompt | get_chat_llm()

    async def __call__(self, state: ConversationState) -> ConversationState:
        plan_summary = "\n".join(state["tasks"]) if state["tasks"] else "No outstanding tasks."
        context_summary = "\n---\n".join(state["context"]) if state["context"] else "No documents found."
        latest_user = next(
            (message for message in reversed(state["messages"]) if message.type == "human"),
            None,
        )
        if latest_user is None:
            return state

        response: AIMessage = await self.chain.ainvoke(
            {
                "history": state["messages"],
                "plan": plan_summary,
                "context": context_summary,
                "question": latest_user.content,
            }
        )
        append_message(state, response)
        return state


__all__ = ["ResponderAgent"]
