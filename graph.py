"""
LangGraph graph assembly — wires all agent nodes together under the Orchestrator supervisor.
"""

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from state import WealthStackState
from orchestrator import orchestrator_node
from agents.seo_agent import seo_agent_node
from agents.content_strategy_agent import content_strategy_agent_node
from agents.content_writer_agent import content_writer_agent_node
from agents.compliance_agent import compliance_agent_node
from agents.analytics_agent import analytics_agent_node
from agents.authority_agent import authority_agent_node
from agents.monetization_agent import monetization_agent_node

# ─── Node registry ────────────────────────────────────────────────────────────

AGENT_NODES = {
    "seo_agent": seo_agent_node,
    "content_strategy_agent": content_strategy_agent_node,
    "content_writer_agent": content_writer_agent_node,
    "compliance_agent": compliance_agent_node,
    "analytics_agent": analytics_agent_node,
    "authority_agent": authority_agent_node,
    "monetization_agent": monetization_agent_node,
}


# ─── Routing function ─────────────────────────────────────────────────────────

def route_from_orchestrator(state: WealthStackState) -> str:
    """Route to the next agent or END based on orchestrator decision."""
    next_node = state.next
    if next_node == "FINISH" or not next_node:
        return END
    if next_node in AGENT_NODES:
        return next_node
    return END


def route_from_agent(state: WealthStackState) -> str:
    """All agents return to orchestrator."""
    return "orchestrator"


# ─── Graph builder ────────────────────────────────────────────────────────────

def build_graph() -> tuple:
    """Build and compile the LangGraph StateGraph. Returns (graph, checkpointer)."""

    checkpointer = MemorySaver()
    builder = StateGraph(WealthStackState)

    # Add orchestrator
    builder.add_node("orchestrator", orchestrator_node)

    # Add all specialist agents
    for name, node_fn in AGENT_NODES.items():
        builder.add_node(name, node_fn)

    # Entry point
    builder.add_edge(START, "orchestrator")

    # Orchestrator routes to agents (conditional)
    builder.add_conditional_edges(
        "orchestrator",
        route_from_orchestrator,
        {name: name for name in AGENT_NODES} | {END: END},
    )

    # All agents return to orchestrator
    for name in AGENT_NODES:
        builder.add_edge(name, "orchestrator")

    graph = builder.compile(checkpointer=checkpointer)
    return graph, checkpointer
