"""
FastAPI backend — exposes the Wealthstack multi-agent system as a REST API.
The CLI (main.py) is kept for local use; this file is the web entry point.
"""

from __future__ import annotations
import uuid
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from langchain_core.messages import HumanMessage, AIMessage

from config import get_tool_capabilities, OPENAI_API_KEY
from state import WealthStackState, SiteContext, AgentArtifacts
from graph import build_graph


# ─── App lifecycle ────────────────────────────────────────────────────────────

_graph = None
_checkpointer = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _graph, _checkpointer
    _graph, _checkpointer = build_graph()
    yield


app = FastAPI(
    title="Wealthstack AI Growth Agent",
    description="Multi-agent system for wealthstack.us — SEO, content, compliance, analytics, and more.",
    version="1.0.0",
    lifespan=lifespan,
)


# ─── Request / Response models ────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    thread_id: Optional[str] = None  # If None, a new session is created


class AgentMessage(BaseModel):
    agent: str
    content: str


class ChatResponse(BaseModel):
    thread_id: str
    messages: list[AgentMessage]
    compliance_status: str
    pending_human_review: bool
    iteration_count: int
    phase: str


class StatusResponse(BaseModel):
    thread_id: str
    iteration_count: int
    agents_called: list[str]
    compliance_status: str
    pending_human_review: bool
    phase: str
    tool_capabilities: dict[str, bool]
    artifacts_available: list[str]


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _extract_new_ai_messages(result: dict) -> list[AgentMessage]:
    """Pull all AI messages out of graph result, labelling by agent name."""
    out = []
    seen_ids = set()
    for msg in result.get("messages", []):
        if not isinstance(msg, AIMessage) or not msg.content:
            continue
        msg_id = getattr(msg, "id", None) or id(msg)
        if msg_id in seen_ids:
            continue
        seen_ids.add(msg_id)
        agent_name = getattr(msg, "name", None) or "orchestrator"
        out.append(AgentMessage(agent=agent_name, content=msg.content))
    return out


def _artifacts_available(result: dict) -> list[str]:
    artifacts = result.get("artifacts", {})
    if isinstance(artifacts, dict):
        return [k for k, v in artifacts.items() if v is not None]
    if hasattr(artifacts, "__dict__"):
        return [k for k, v in artifacts.__dict__.items() if v is not None]
    return []


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {
        "status": "ok",
        "openai_configured": bool(OPENAI_API_KEY and OPENAI_API_KEY != "sk-..."),
        "tool_capabilities": get_tool_capabilities(),
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not OPENAI_API_KEY or OPENAI_API_KEY == "sk-...":
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY is not configured.")

    thread_id = req.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    try:
        result = await _graph.ainvoke(
            {"messages": [HumanMessage(content=req.message)]},
            config=config,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    messages = _extract_new_ai_messages(result)

    return ChatResponse(
        thread_id=thread_id,
        messages=messages,
        compliance_status=result.get("compliance_status", "not_reviewed"),
        pending_human_review=result.get("pending_human_review", False),
        iteration_count=result.get("iteration_count", 0),
        phase=result.get("context", {}).get("current_phase", "foundation")
        if isinstance(result.get("context"), dict)
        else getattr(result.get("context"), "current_phase", "foundation"),
    )


@app.get("/api/status/{thread_id}", response_model=StatusResponse)
async def get_status(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    state = await _graph.aget_state(config)

    if not state or not state.values:
        raise HTTPException(status_code=404, detail="Session not found.")

    v = state.values
    context = v.get("context", {})
    phase = context.get("current_phase", "foundation") if isinstance(context, dict) else getattr(context, "current_phase", "foundation")

    return StatusResponse(
        thread_id=thread_id,
        iteration_count=v.get("iteration_count", 0),
        agents_called=list(set(v.get("route_history", []))),
        compliance_status=v.get("compliance_status", "not_reviewed"),
        pending_human_review=v.get("pending_human_review", False),
        phase=phase,
        tool_capabilities=v.get("tool_capabilities", get_tool_capabilities()),
        artifacts_available=_artifacts_available(v),
    )


@app.get("/api/agents")
def list_agents():
    """Returns metadata about all available agents."""
    return {
        "agents": [
            {"id": "seo_agent", "name": "SEO Agent", "icon": "🔍",
             "description": "Keyword research, technical audits, competitor gap analysis, schema markup"},
            {"id": "content_strategy_agent", "name": "Content Strategy Agent", "icon": "📅",
             "description": "Content calendar, topic clusters, pillar strategy, content mix planning"},
            {"id": "content_writer_agent", "name": "Content Writer Agent", "icon": "✍️",
             "description": "Article outlines, first drafts, content briefs, repurposing plans"},
            {"id": "compliance_agent", "name": "Compliance Agent", "icon": "⚖️",
             "description": "FINRA/SEC pre-screening, disclaimer generation, publish checklist"},
            {"id": "analytics_agent", "name": "Analytics Agent", "icon": "📊",
             "description": "Traffic reports, KPI snapshots, Search Console data, content performance"},
            {"id": "authority_agent", "name": "Authority Agent", "icon": "🔗",
             "description": "Backlink strategy, HARO outreach, guest post targeting, domain authority"},
            {"id": "monetization_agent", "name": "Monetization Agent", "icon": "💰",
             "description": "Affiliate programs, lead magnets, email sequences, revenue projections"},
        ]
    }


# ─── Serve frontend ───────────────────────────────────────────────────────────

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
def serve_ui():
    return FileResponse("static/index.html")
