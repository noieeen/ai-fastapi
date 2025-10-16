from __future__ import annotations

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.agents.base import Agent
from app.graph.state import ConversationState, append_message
from app.infrastructure.azure_openai import get_chat_llm


class PlannerAgent(Agent):
    """Break the user request into actionable tasks for downstream agents."""

    name = "planner"
    description = "Decomposes user goals into tool calls and research steps."

    def __init__(self) -> None:
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    (
                        "You are a planning specialist. Decompose the latest user question into at most "
                        "three concrete tasks that other agents can execute. Respond with a numbered "
                        "list. If no new tasks are required, respond with 'No additional tasks.'."
                    ),
                ),
                MessagesPlaceholder("history"),
                ("human", "{question}"),
            ]
        )
        self.chain = prompt | get_chat_llm()

    async def __call__(self, state: ConversationState) -> ConversationState:
        latest_user = next(
            (message for message in reversed(state["messages"]) if isinstance(message, HumanMessage)),
            None,
        )
        if latest_user is None:
            return state

        response: AIMessage = await self.chain.ainvoke(
            {"history": state["messages"], "question": latest_user.content}
        )
        append_message(state, response)

        plan_lines = [
            line.strip()
            for line in response.content.splitlines()
            if line.strip() and not line.lower().startswith("no additional tasks")
        ]
        state["tasks"].extend(plan_lines)
        return state


__all__ = ["PlannerAgent"]
