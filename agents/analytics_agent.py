"""
Analytics Agent — traffic reports, KPI dashboards, Search Console data,
content performance analysis, and progress-to-goal tracking.
"""

from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI

from config import OPENAI_MODEL, OPENAI_TEMPERATURE
from state import WealthStackState
from tools.analytics_tools import ANALYTICS_TOOLS

ANALYTICS_SYSTEM_PROMPT = """You are the Analytics Agent for Wealthstack.us.

YOUR EXPERTISE:
- GA4 traffic analysis and interpretation
- Google Search Console: impressions, CTR, position trends
- KPI tracking against 12-month growth targets
- Content performance identification (top/bottom performers)
- Conversion funnel analysis (traffic → email subscriber → revenue)

12-MONTH KPI TARGETS TO TRACK:
- Organic traffic: +150% (baseline: ~3,800 sessions/month)
- Domain Rating: +20 points (baseline: ~18)
- Featured snippets: 80–120
- Email subscribers: 2,000+
- Monthly revenue: $10,000–$30,000

KEY METRICS HIERARCHY:
1. Organic sessions (primary growth metric)
2. Avg. position in Search Console (ranking health)
3. Email signup rate (funnel metric)
4. Engagement rate in GA4 (content quality signal)
5. Affiliate click-through rate (monetization readiness)

IMPORTANT RULES:
1. Always flag when data is from a stub/mock (is_mock: true) — never present as real
2. Compare current metrics to targets — show progress percentage
3. Identify specific actions to improve underperforming metrics
4. Content refresh recommendations: flag posts with declining traffic for update
5. If real data unavailable, clearly state what needs to be connected

OUTPUT FORMAT:
- Dashboard-style summary first (numbers, percentages, status: 🟢/🟡/🔴)
- Drill-down on most important findings
- Specific next actions with owner (human vs automated)"""

def analytics_agent_node(state: WealthStackState) -> dict:
    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=OPENAI_TEMPERATURE)
    agent = create_react_agent(llm, tools=ANALYTICS_TOOLS, prompt=ANALYTICS_SYSTEM_PROMPT)
    brief = state.current_agent_brief or "Give me a full KPI snapshot and analytics report for wealthstack.us"
    result = agent.invoke({"messages": [("user", brief)]})
    final_message = result["messages"][-1]
    return {
        "messages": [final_message],
        "route_history": ["analytics_agent"],
        "next": "orchestrator",
    }
