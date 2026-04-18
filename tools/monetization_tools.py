"""
Monetization tools — affiliate programs, lead magnets, email sequences.
"""

from langchain_core.tools import tool


AFFILIATE_PROGRAMS = [
    {
        "program": "Personal Capital (Empower)",
        "commission": "$100–$150 per qualified lead",
        "cookie_days": 30,
        "audience_fit": "HNWIs wanting portfolio tracking",
        "apply_url": "https://www.empower.com/advisor-affiliate",
        "status": "open",
    },
    {
        "program": "Betterment for Advisors",
        "commission": "Revenue share (0.1% AUM referred)",
        "cookie_days": 60,
        "audience_fit": "RIAs/advisors",
        "apply_url": "https://www.betterment.com/advisors",
        "status": "open",
    },
    {
        "program": "Riskalyze (Nitrogen)",
        "commission": "$200–$500 per advisor signup",
        "cookie_days": 45,
        "audience_fit": "Financial advisors",
        "apply_url": "https://riskalyze.com/partners",
        "status": "open",
    },
    {
        "program": "MoneyGuidePro",
        "commission": "$150 per trial conversion",
        "cookie_days": 30,
        "audience_fit": "Financial planners",
        "apply_url": "Direct outreach to partnerships team",
        "status": "inquiry required",
    },
    {
        "program": "Kubera (Net Worth Tracker)",
        "commission": "30% recurring commission",
        "cookie_days": 90,
        "audience_fit": "HNWIs tracking assets",
        "apply_url": "https://www.kubera.com/affiliates",
        "status": "open",
    },
]


@tool
def get_affiliate_recommendations(audience: str = "HNWI") -> dict:
    """Get affiliate program recommendations matched to audience type."""
    filtered = [
        p for p in AFFILIATE_PROGRAMS
        if audience.lower() in p["audience_fit"].lower()
        or "HNWI" in audience.upper()
    ]
    return {
        "is_mock": False,
        "source": "curated-list",
        "audience": audience,
        "programs": filtered or AFFILIATE_PROGRAMS,
        "note": "Verify commission rates directly — programs update terms regularly.",
    }


@tool
def lead_magnet_ideas(pillar_topic: str) -> dict:
    """Generate lead magnet ideas for a content pillar topic."""
    return {
        "is_mock": False,
        "source": "generated",
        "pillar_topic": pillar_topic,
        "lead_magnets": [
            {
                "title": f"The HNW {pillar_topic} Checklist 2026",
                "format": "PDF",
                "estimated_conversion": "3–5% of page visitors",
                "tool": "Canva or Visme for design",
            },
            {
                "title": f"Free {pillar_topic} Calculator",
                "format": "Interactive web tool",
                "estimated_conversion": "8–12% of page visitors",
                "tool": "Calconic or custom JS embed",
            },
            {
                "title": f"7-Day {pillar_topic} Email Course",
                "format": "Email sequence",
                "estimated_conversion": "5–8% of page visitors",
                "tool": "ConvertKit or Beehiiv",
            },
        ],
    }


@tool
def email_sequence_planner(lead_magnet: str, sequence_length: int = 7) -> dict:
    """Plan a nurture email sequence for a lead magnet subscriber."""
    sequence = []
    templates = [
        ("Welcome + Deliver Lead Magnet", "immediate"),
        ("The #1 Mistake Most {audience} Make", "Day 2"),
        ("Case Study: How [Anonymized Client] Achieved X", "Day 4"),
        ("3 Strategies You Can Implement This Week", "Day 6"),
        ("Common Questions Answered", "Day 8"),
        ("Introducing Our Premium Content / Advisory Service", "Day 10"),
        ("Last Chance: Free Consultation / Resource", "Day 14"),
    ]
    for i in range(min(sequence_length, len(templates))):
        subject, timing = templates[i]
        sequence.append({"email": i + 1, "subject": subject, "send_timing": timing})
    return {
        "is_mock": False,
        "source": "generated",
        "lead_magnet": lead_magnet,
        "sequence": sequence,
        "platform_recommendation": "ConvertKit (best for finance creators) or Beehiiv (newsletter-first)",
    }


@tool
def revenue_projection(monthly_traffic: int, email_list_size: int) -> dict:
    """Project monthly revenue based on traffic and email list size."""
    cpm_range = (15, 45)  # Finance display ad CPM
    affiliate_ctr = 0.015
    affiliate_avg_commission = 120
    email_revenue_per_sub = 1.0  # industry avg $/subscriber/month

    display_low = (monthly_traffic / 1000) * cpm_range[0]
    display_high = (monthly_traffic / 1000) * cpm_range[1]
    affiliate_rev = monthly_traffic * affiliate_ctr * affiliate_avg_commission
    email_rev = email_list_size * email_revenue_per_sub

    return {
        "is_mock": False,
        "source": "industry-benchmarks",
        "inputs": {"monthly_traffic": monthly_traffic, "email_list_size": email_list_size},
        "projections": {
            "display_ads_usd": f"${display_low:,.0f}–${display_high:,.0f}",
            "affiliate_revenue_usd": f"${affiliate_rev:,.0f}",
            "email_revenue_usd": f"${email_rev:,.0f}",
            "total_low_usd": f"${(display_low + affiliate_rev + email_rev):,.0f}",
            "total_high_usd": f"${(display_high + affiliate_rev + email_rev):,.0f}",
        },
        "note": "Finance CPM: $15–$45. Affiliate CTR: 1.5% avg. Email: $1/sub/month benchmark.",
    }


MONETIZATION_TOOLS = [
    get_affiliate_recommendations,
    lead_magnet_ideas,
    email_sequence_planner,
    revenue_projection,
]
