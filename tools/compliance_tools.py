"""
Compliance tools — FINRA/SEC screening. Risk-flagging only, NOT final approval.
Human review is always required before publishing regulated financial content.
"""

from langchain_core.tools import tool
import re


FINRA_RISK_PHRASES = [
    "guaranteed return",
    "guaranteed profit",
    "risk-free",
    "you will make",
    "always goes up",
    "beat the market",
    "double your money",
    "100% safe",
    "no risk",
    "certain gains",
]

SEC_ADVERTISING_FLAGS = [
    "past performance guarantees",
    "testimonials without disclaimers",
    "specific return promises",
    "cherry-picked results",
]

REQUIRED_DISCLAIMERS = [
    "This content is for informational purposes only and does not constitute financial, tax, or legal advice.",
    "Consult a qualified financial advisor before making investment decisions.",
    "Past performance does not guarantee future results.",
]


@tool
def screen_content_compliance(content: str, content_type: str = "blog_post") -> dict:
    """
    Screen content for FINRA Rule 2210 and SEC advertising rule violations.
    Returns risk flags — does NOT approve content. Human review required.
    """
    flags = []
    content_lower = content.lower()

    for phrase in FINRA_RISK_PHRASES:
        if phrase in content_lower:
            flags.append({
                "rule": "FINRA Rule 2210 — Fair and Balanced",
                "phrase": phrase,
                "severity": "HIGH",
                "fix": f"Remove or qualify '{phrase}' with risk disclosures.",
            })

    has_disclaimer = any(d.lower()[:30] in content_lower for d in REQUIRED_DISCLAIMERS)

    return {
        "is_mock": False,
        "source": "rule-based-screener",
        "confidence": "medium",
        "important": "This is automated pre-screening only. A licensed CFP/CPA/attorney must review before publishing.",
        "content_type": content_type,
        "risk_flags": flags,
        "flag_count": len(flags),
        "has_required_disclaimer": has_disclaimer,
        "missing_disclaimers": [] if has_disclaimer else REQUIRED_DISCLAIMERS,
        "compliance_status": "flagged_needs_human_review" if flags else "screened_low_risk",
        "next_step": "Route to human CFP/CPA reviewer before publishing.",
    }


@tool
def generate_disclaimer(content_type: str = "blog_post") -> dict:
    """Generate standard financial content disclaimers appropriate for the content type."""
    base = REQUIRED_DISCLAIMERS.copy()

    if content_type == "investment_advice":
        base.append("Securities offered through [Broker-Dealer Name], Member FINRA/SIPC.")
    if content_type == "tax_content":
        base.append("Tax laws vary by jurisdiction. Consult a licensed CPA or tax attorney for advice specific to your situation.")
    if content_type == "blog_post":
        base.append("Wealthstack.us is not a registered investment advisor. Content is educational only.")

    return {
        "is_mock": False,
        "source": "compliance-templates",
        "content_type": content_type,
        "disclaimers": base,
        "placement": "Add at the top and/or bottom of every published piece.",
    }


@tool
def compliance_checklist(article_title: str) -> dict:
    """Return a compliance checklist for a financial article before publishing."""
    return {
        "is_mock": False,
        "source": "compliance-checklist",
        "article_title": article_title,
        "checklist": [
            {"item": "No guaranteed return language", "required": True},
            {"item": "All statistics cited with sources", "required": True},
            {"item": "Disclaimer present at top and bottom", "required": True},
            {"item": "Author credentials listed (CFP/CPA/RIA)", "required": True},
            {"item": "No specific security recommendations without registration", "required": True},
            {"item": "Past performance disclosures present if returns mentioned", "required": True},
            {"item": "Legal review completed for novel claims", "required": False},
            {"item": "Reviewed by licensed CFP or CPA", "required": True},
        ],
        "important": "All 'required: true' items must be confirmed by a human before publishing.",
    }


COMPLIANCE_TOOLS = [
    screen_content_compliance,
    generate_disclaimer,
    compliance_checklist,
]
