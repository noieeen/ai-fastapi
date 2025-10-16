from langgraph.graph import END, START, StateGraph

from app.agents import PlannerAgent, ResponderAgent, RetrievalAgent
from app.graph.state import ConversationState


def build_conversation_graph():
    """Create and compile the LangGraph responsible for multi-agent orchestration."""
    graph = StateGraph(ConversationState)

    planner = PlannerAgent()
    retriever = RetrievalAgent()
    responder = ResponderAgent()

    graph.add_node(planner.name, planner)
    graph.add_node(retriever.name, retriever)
    graph.add_node(responder.name, responder)

    graph.add_edge(START, planner.name)
    graph.add_edge(planner.name, retriever.name)
    graph.add_edge(retriever.name, responder.name)
    graph.add_edge(responder.name, END)

    return graph.compile()


__all__ = ["build_conversation_graph"]
