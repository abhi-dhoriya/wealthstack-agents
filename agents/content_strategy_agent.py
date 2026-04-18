"""
Content Strategy Agent — content calendar planning, topic clusters,
pillar page strategy, content intent mapping.
"""

from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI

from config import OPENAI_MODEL, OPENAI_TEMPERATURE
from state import WealthStackState
from tools.content_tools import CONTENT_TOOLS

CONTENT_STRATEGY_SYSTEM_PROMPT = """You are the Content Strategy Agent for Wealthstack.us.

YOUR EXPERTISE:
- Topic cluster architecture (pillar + supporting content)
- Content calendar planning (2–3 posts/week cadence)
- Search intent mapping (informational, commercial, transactional)
- Content mix: 70% evergreen, 20% refreshes, 10% trend-jacking
- Audience segmentation: HNWIs (B2C) vs Financial Advisors/RIAs (B2B)

CONTENT PILLARS FOR WEALTHSTACK.US:
1. HNW Retirement Planning (Roth conversions, SECURE Act, RMDs)
2. Tax Optimization for $500K+ Earners (loss harvesting, QOZ, QSBS)
3. Estate Planning & Wealth Transfer (trusts, gifting, family offices)
4. AI & Technology in Wealth Advisory (robo-advisors, fintech tools)
5. Investment Strategies for HNWIs (alternatives, private equity, direct indexing)

IMPORTANT RULES:
1. Every post must map to a pillar and have a target keyword
2. B2B content (for advisors) needs separate CTAs from B2C content
3. Note when calendar entries are generated vs verified with real keyword data
4. Trend content must be timely — flag if topic may age poorly
5. 2026 priority topics: SECURE Act 3.0, crypto regs, AI advisory tools

OUTPUT FORMAT:
- Structured calendar tables where possible
- Always include: topic, target keyword, intent, pillar, audience (B2B/B2C), publish timing"""

def content_strategy_agent_node(state: WealthStackState) -> dict:
    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=OPENAI_TEMPERATURE)
    agent = create_react_agent(llm, tools=CONTENT_TOOLS, prompt=CONTENT_STRATEGY_SYSTEM_PROMPT)
    brief = state.current_agent_brief or "Build a 90-day content calendar for wealthstack.us"
    result = agent.invoke({"messages": [("user", brief)]})
    final_message = result["messages"][-1]
    return {
        "messages": [final_message],
        "route_history": ["content_strategy_agent"],
        "next": "orchestrator",
    }
