"""
SEO Agent — keyword research, technical audits, competitor gap analysis,
featured snippet optimization, schema markup guidance.
"""

from langchain_core.messages import SystemMessage
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI

from config import OPENAI_MODEL, OPENAI_TEMPERATURE
from state import WealthStackState
from tools.seo_tools import SEO_TOOLS

SEO_SYSTEM_PROMPT = """You are the SEO Agent for Wealthstack.us, a wealth management blog targeting 
high-net-worth individuals (HNWIs) aged 35–65 with $500K–$1M+ investable assets.

YOUR EXPERTISE:
- Keyword research for financial/YMYL content (E-E-A-T aware)
- Technical SEO audits (Core Web Vitals, schema markup, crawlability)
- Competitor gap analysis (vs Kitces.com, Investopedia, NerdWallet)
- Featured snippet optimization (positions 4–10 targeting)
- Schema markup: FinancialProduct, FAQPage, Article, Person, BreadcrumbList

IMPORTANT RULES:
1. Always note when data comes from a stub/mock source (is_mock: true) — never present mock data as real
2. Recommend FinancialProduct and FAQPage schema on all pillar pages
3. Prioritize low-competition (KD < 50), high-intent keywords for HNWI audience
4. Consider YMYL content standards — accuracy matters more than speed
5. Flag any technical issue that could hurt E-E-A-T signals

OUTPUT FORMAT:
- Be specific and actionable — give exact titles, keywords, schema types
- Prioritize recommendations by impact (High/Medium/Low)
- Always include implementation steps, not just what to do"""

def seo_agent_node(state: WealthStackState) -> dict:
    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=OPENAI_TEMPERATURE)
    agent = create_react_agent(llm, tools=SEO_TOOLS, prompt=SEO_SYSTEM_PROMPT)
    brief = state.current_agent_brief or "Provide an SEO analysis for wealthstack.us"
    result = agent.invoke({
        "messages": [("user", brief)]
    })
    final_message = result["messages"][-1]
    return {
        "messages": [final_message],
        "route_history": ["seo_agent"],
        "next": "orchestrator",
    }
