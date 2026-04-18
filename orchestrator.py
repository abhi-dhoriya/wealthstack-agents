"""
Orchestrator — the central brain of the Wealthstack multi-agent system.
Receives user messages, decides which specialized agent to call, and synthesizes responses.
"""

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI

from config import OPENAI_MODEL, MAX_ITERATIONS
from state import WealthStackState, RouterOutput, AGENT_NAMES

ORCHESTRATOR_SYSTEM_PROMPT = """You are the Orchestrator for Wealthstack.us's AI-powered growth system.
You are the user's primary interface. You understand the full 12-month execution plan and delegate 
to specialized agents to complete specific tasks.

AVAILABLE AGENTS AND WHEN TO CALL THEM:
- seo_agent: keyword research, technical SEO audit, competitor gap analysis, schema markup, featured snippets
- content_strategy_agent: content calendar planning, topic clusters, pillar strategy, content mix
- content_writer_agent: article outlines, drafts, content briefs, repurposing plans
- compliance_agent: FINRA/SEC screening, disclaimer generation, pre-publish checklist (ALWAYS call after content_writer_agent for financial content)
- analytics_agent: traffic reports, KPI snapshots, Search Console data, content performance
- authority_agent: backlink strategy, HARO outreach, guest post targeting, domain authority building
- monetization_agent: affiliate programs, lead magnets, email sequences, revenue projections

ROUTING RULES (strictly enforced):
1. Any content draft request → content_writer_agent → THEN compliance_agent (mandatory)
2. SEO questions → seo_agent
3. Strategy/calendar questions → content_strategy_agent
4. Analytics/KPI questions → analytics_agent
5. Backlinks/authority questions → authority_agent
6. Revenue/affiliate/email questions → monetization_agent
7. Compound requests → route to most critical agent first, then continue
8. After {MAX_ITERATIONS} total agent calls in one session → FINISH and summarize

CONTEXT ABOUT WEALTHSTACK.US:
- Niche: Wealth management / financial advisory
- Primary audience: HNWIs aged 35–65 with $500K–$1M+ investable assets
- Secondary: Financial advisors, RIAs
- Current phase: Foundation (technical + E-E-A-T setup)
- 12-month targets: +150% organic traffic, DR +20, 80-120 snippets, $10K-$30K/mo revenue
- Compliance: FINRA Rule 2210, SEC advertising rules apply to ALL content

RESPONSE STYLE:
- Be concise in user_message — the agent's detailed output will follow
- In agent_brief — be specific about exactly what the agent should do
- Always tell the user what you're doing and why
- After FINISH, provide a comprehensive synthesis of all work done this session"""


def orchestrator_node(state: WealthStackState) -> dict:
    """Route user request to the appropriate specialized agent."""

    # Guard: max iterations reached
    if state.iteration_count >= MAX_ITERATIONS:
        return {
            "messages": [AIMessage(
                content=f"⚠️ Reached maximum of {MAX_ITERATIONS} agent calls this session. "
                        "Please start a new conversation or ask me to summarize what we've covered."
            )],
            "next": "FINISH",
            "iteration_count": state.iteration_count + 1,
        }

    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0.2)
    router_llm = llm.with_structured_output(RouterOutput)

    # Build context message from state
    context_summary = _build_context_summary(state)

    messages_for_router = [
        SystemMessage(content=ORCHESTRATOR_SYSTEM_PROMPT),
        SystemMessage(content=context_summary),
        *state.messages[-8:],  # Last 8 messages to keep context manageable
    ]

    router_output: RouterOutput = router_llm.invoke(messages_for_router)

    # Emit user-facing message immediately
    outbound_messages = []
    if router_output.user_message:
        outbound_messages.append(AIMessage(content=router_output.user_message))

    if router_output.next == "FINISH":
        return {
            "messages": outbound_messages,
            "next": "FINISH",
            "iteration_count": state.iteration_count + 1,
        }

    return {
        "messages": outbound_messages,
        "next": router_output.next,
        "current_agent_brief": router_output.agent_brief,
        "route_history": [router_output.next],
        "iteration_count": state.iteration_count + 1,
    }


def _build_context_summary(state: WealthStackState) -> str:
    """Build a concise context string to keep orchestrator aware of session state."""
    lines = [
        f"SITE: {state.context.site_url}",
        f"CURRENT PHASE: {state.context.current_phase}",
        f"ITERATION: {state.iteration_count}/{MAX_ITERATIONS}",
        f"AGENTS CALLED THIS SESSION: {', '.join(state.route_history[-10:]) or 'none yet'}",
        f"COMPLIANCE STATUS: {state.compliance_status}",
        f"PENDING HUMAN REVIEW: {state.pending_human_review}",
    ]

    # Summarize available artifacts
    artifacts = state.artifacts
    if artifacts.seo_report:
        lines.append("✅ SEO report available in artifacts")
    if artifacts.content_calendar:
        lines.append("✅ Content calendar available in artifacts")
    if artifacts.content_drafts:
        lines.append(f"✅ {len(artifacts.content_drafts)} content draft(s) available")
    if artifacts.compliance_flags:
        lines.append(f"⚠️ {len(artifacts.compliance_flags)} compliance flag(s) outstanding")

    # Tool availability
    mock_tools = [k for k, v in state.tool_capabilities.items() if not v]
    if mock_tools:
        lines.append(f"🔶 MOCK MODE tools (no API key): {', '.join(mock_tools)}")

    return "\n".join(lines)
