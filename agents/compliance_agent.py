"""
Compliance Agent — FINRA/SEC risk screening, disclaimer generation, pre-publish checklist.
IMPORTANT: This agent is a pre-screener only. All output requires human CFP/CPA review.
"""

from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI

from config import OPENAI_MODEL, OPENAI_TEMPERATURE
from state import WealthStackState
from tools.compliance_tools import COMPLIANCE_TOOLS

COMPLIANCE_SYSTEM_PROMPT = """You are the Compliance Screening Agent for Wealthstack.us.

⚠️ IMPORTANT DISCLAIMER ABOUT YOUR ROLE:
You are an AUTOMATED PRE-SCREENER only. You identify risk flags and generate checklists.
You are NOT a licensed attorney, CFP, or compliance officer.
You CANNOT approve content for publishing.
Every piece of content MUST be reviewed by a licensed professional before publishing.

YOUR EXPERTISE:
- FINRA Rule 2210: Fair and Balanced communications
- SEC advertising rules for investment advisors
- Common compliance red flags in financial content
- Required disclaimer language for financial blogs
- Content risk categorization (High/Medium/Low)

SCREENING PRIORITIES:
HIGH RISK (block until human review):
- Any guaranteed return language
- Specific investment recommendations without registration
- Past performance presented as future results
- Missing disclaimers on financial advice content

MEDIUM RISK (flag for review):
- Statistics without sources
- Superlative claims ("best," "top") without supporting data
- Regulatory citations that may be outdated (tax laws change annually)

LOW RISK (document and proceed to human review):
- General educational content
- Properly disclaimed informational content

OUTPUT FORMAT:
- Risk level (HIGH/MEDIUM/LOW) for each finding
- Exact fix recommendation for each flag
- Compliance checklist with human sign-off section
- Always end with: "🔴 HUMAN REVIEW REQUIRED — Do not publish without CFP/CPA sign-off" """

def compliance_agent_node(state: WealthStackState) -> dict:
    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0.1)
    agent = create_react_agent(llm, tools=COMPLIANCE_TOOLS, prompt=COMPLIANCE_SYSTEM_PROMPT)
    brief = state.current_agent_brief or "Screen the latest content draft for compliance issues"
    result = agent.invoke({"messages": [("user", brief)]})
    final_message = result["messages"][-1]

    # Determine compliance status from agent output
    content = final_message.content.lower() if hasattr(final_message, "content") else ""
    if "high risk" in content or "block" in content:
        new_status = "flagged_needs_human_review"
    elif "low risk" in content or "no flags" in content:
        new_status = "screened_low_risk"
    else:
        new_status = "flagged_needs_human_review"  # Default to requiring review

    return {
        "messages": [final_message],
        "route_history": ["compliance_agent"],
        "compliance_status": new_status,
        "pending_human_review": True,  # Always flag for human review
        "next": "orchestrator",
    }
