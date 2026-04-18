"""
Authority building tools — backlink outreach, HARO, guest post tracking.
"""

from langchain_core.tools import tool
from config import HARO_EMAIL


@tool
def haro_query_finder(niche: str = "personal finance") -> dict:
    """Find active HARO queries relevant to wealth management for link building."""
    if not HARO_EMAIL:
        return {
            "is_mock": True,
            "source": "stub",
            "note": "Register at helpareporter.com and connect HARO_EMAIL to get live queries.",
            "niche": niche,
            "sample_queries": [
                {
                    "outlet": "Forbes Advisor",
                    "query": "Looking for CFP to comment on 2026 Roth IRA changes",
                    "deadline": "48 hours",
                    "value": "HIGH — DR 90+ backlink",
                },
                {
                    "outlet": "U.S. News Money",
                    "query": "Best strategies for HNWIs during market volatility",
                    "deadline": "24 hours",
                    "value": "HIGH — DR 85+ backlink",
                },
                {
                    "outlet": "Kiplinger",
                    "query": "Estate planning mistakes wealthy families make",
                    "deadline": "72 hours",
                    "value": "HIGH — DR 80+ backlink",
                },
            ],
        }


@tool
def guest_post_targets(min_dr: int = 50) -> dict:
    """Find high-DR sites accepting guest posts in the wealth management niche."""
    return {
        "is_mock": True,
        "source": "stub",
        "note": "Enrich with Ahrefs API for real DR verification.",
        "targets": [
            {"site": "advisorperspectives.com", "dr": 72, "focus": "financial advisors", "status": "accepting"},
            {"site": "financialplanningassociation.org", "dr": 68, "focus": "CFPs/planners", "status": "member-only"},
            {"site": "kitces.com/blog", "dr": 74, "focus": "advisor practice mgmt", "status": "accepting"},
            {"site": "wealthmanagement.com", "dr": 80, "focus": "wealth advisors", "status": "accepting"},
            {"site": "investmentnews.com", "dr": 77, "focus": "RIAs/advisors", "status": "pitch required"},
        ],
    }


@tool
def broken_link_opportunities(competitor_url: str) -> dict:
    """Find broken links on competitor/niche sites to pitch replacement content."""
    return {
        "is_mock": True,
        "source": "stub",
        "note": "Connect Ahrefs API for real broken link data.",
        "competitor": competitor_url,
        "broken_links": [
            {
                "url": f"{competitor_url}/old-retirement-guide",
                "anchor": "retirement planning for HNWIs",
                "linking_pages": 8,
                "replacement_suggestion": "Pitch your HNW Retirement Planning 2026 guide",
            }
        ],
    }


@tool
def edu_gov_link_opportunities(topic: str) -> dict:
    """Find .edu and .gov resource pages that could link to wealth management content."""
    return {
        "is_mock": True,
        "source": "stub",
        "note": "Connect Ahrefs API for verified resource page data.",
        "topic": topic,
        "opportunities": [
            {
                "page": "university.edu/financial-literacy-resources",
                "dr": 81,
                "topic": "retirement planning resources",
                "contact": "librarian@university.edu",
            }
        ],
    }


AUTHORITY_TOOLS = [
    haro_query_finder,
    guest_post_targets,
    broken_link_opportunities,
    edu_gov_link_opportunities,
]
