"""
Shared state schema for the Wealthstack multi-agent system.
All agents read from and write to this state.
"""

from __future__ import annotations
from typing import Annotated, Any, Literal, Optional
import operator
from pydantic import BaseModel, Field
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


# ─── Agent names ────────────────────────────────────────────────────────────

AGENT_NAMES = Literal[
    "seo_agent",
    "content_strategy_agent",
    "content_writer_agent",
    "compliance_agent",
    "analytics_agent",
    "authority_agent",
    "monetization_agent",
    "FINISH",
]


# ─── Site context (typed, stable contract across all agents) ────────────────

class SiteContext(BaseModel):
    site_url: str = "https://wealthstack.us"
    niche: str = "wealth management / financial advisory"
    primary_audience: str = "HNWIs aged 35–65 with $500K–$1M+ investable assets"
    secondary_audience: str = "Financial advisors, RIAs, millennial wealth builders"
    competitors: list[str] = Field(
        default=["kitces.com", "nerdwallet.com", "investopedia.com"]
    )
    current_phase: Literal["foundation", "content", "authority", "scale"] = "foundation"
    goals: list[str] = Field(
        default=[
            "+150% organic traffic in 12 months",
            "Domain Rating +20 points",
            "80–120 featured snippets",
            "$10K–$30K/month revenue by month 12",
        ]
    )
    constraints: list[str] = Field(
        default=[
            "FINRA Rule 2210 compliance required",
            "SEC advertising rules apply",
            "All financial claims need expert CFP/CPA review",
        ]
    )


# ─── Per-agent artifact store ────────────────────────────────────────────────

class AgentArtifacts(BaseModel):
    """Structured outputs from each agent — persisted across turns."""
    seo_report: Optional[dict[str, Any]] = None
    content_calendar: Optional[dict[str, Any]] = None
    content_drafts: Optional[list[dict[str, Any]]] = None
    compliance_flags: Optional[list[dict[str, Any]]] = None
    analytics_report: Optional[dict[str, Any]] = None
    authority_plan: Optional[dict[str, Any]] = None
    monetization_plan: Optional[dict[str, Any]] = None


# ─── Compliance status ───────────────────────────────────────────────────────

ComplianceStatus = Literal[
    "not_reviewed",
    "flagged_needs_human_review",
    "screened_low_risk",
    "approved_for_publish",
]


# ─── Router output (structured output from Orchestrator) ────────────────────

class RouterOutput(BaseModel):
    """Orchestrator's routing decision on each turn."""
    next: AGENT_NAMES = Field(description="Which agent to call next, or FINISH.")
    agent_brief: str = Field(
        description="Specific instruction passed to the called agent. Empty if FINISH."
    )
    user_message: str = Field(
        description="What to display to the user right now (progress update or final answer)."
    )
    reason: str = Field(description="One-sentence justification for this routing decision.")


# ─── Full graph state ────────────────────────────────────────────────────────

class WealthStackState(BaseModel):
    # Conversation history (append-only via add_messages reducer)
    messages: Annotated[list[BaseMessage], add_messages] = Field(default_factory=list)

    # Routing
    next: str = "orchestrator"
    route_history: Annotated[list[str], operator.add] = Field(default_factory=list)
    current_agent_brief: str = ""
    iteration_count: int = 0

    # Domain context
    context: SiteContext = Field(default_factory=SiteContext)

    # Accumulated agent outputs
    artifacts: AgentArtifacts = Field(default_factory=AgentArtifacts)

    # Compliance gating
    compliance_status: ComplianceStatus = "not_reviewed"
    pending_human_review: bool = False

    # Error tracking
    errors: Annotated[list[str], operator.add] = Field(default_factory=list)

    # Tool availability flags (False = stub/mock mode)
    tool_capabilities: dict[str, bool] = Field(
        default_factory=lambda: {
            "semrush": False,
            "ahrefs": False,
            "surfer_seo": False,
            "ga4": False,
            "search_console": False,
            "originality_ai": False,
            "haro": False,
        }
    )
