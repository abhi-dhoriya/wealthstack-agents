"""
SEO tools — stubs with is_mock flag. Swap real implementations when API keys are set.
"""

from langchain_core.tools import tool
from config import SEMRUSH_API_KEY, AHREFS_API_KEY


def _is_mock(key: str) -> bool:
    return not bool(key)


@tool
def keyword_research(topic: str, difficulty_max: int = 50) -> dict:
    """Research keywords for a given topic targeting low-competition, high-intent terms."""
    if _is_mock(SEMRUSH_API_KEY):
        return {
            "is_mock": True,
            "source": "stub",
            "confidence": "low",
            "note": "Connect Semrush API key for real data.",
            "topic": topic,
            "sample_keywords": [
                {"keyword": f"best {topic} for high net worth", "volume": 1200, "kd": 35, "intent": "commercial"},
                {"keyword": f"{topic} strategies 2026", "volume": 880, "kd": 28, "intent": "informational"},
                {"keyword": f"{topic} advisor near me", "volume": 2400, "kd": 42, "intent": "transactional"},
            ],
        }
    # TODO: Real Semrush implementation
    # from semrush import SemrushClient
    # client = SemrushClient(SEMRUSH_API_KEY)
    # return client.keyword_overview(topic, difficulty_max=difficulty_max)


@tool
def competitor_gap_analysis(competitor_url: str) -> dict:
    """Find content gaps between wealthstack.us and a competitor."""
    if _is_mock(AHREFS_API_KEY):
        return {
            "is_mock": True,
            "source": "stub",
            "confidence": "low",
            "note": "Connect Ahrefs API key for real gap data.",
            "competitor": competitor_url,
            "gap_topics": [
                "HNW tax-loss harvesting strategies",
                "SECURE Act 3.0 retirement changes",
                "AI-driven portfolio rebalancing tools",
                "Family office setup guide",
                "Qualified opportunity zone investing",
            ],
        }
    # TODO: Real Ahrefs content gap implementation


@tool
def technical_seo_audit(site_url: str) -> dict:
    """Run a technical SEO audit — checks Core Web Vitals, schema, HTTPS, crawlability."""
    if _is_mock(SEMRUSH_API_KEY):
        return {
            "is_mock": True,
            "source": "stub",
            "confidence": "low",
            "note": "Run Screaming Frog locally or connect Semrush for a real audit.",
            "site_url": site_url,
            "critical_issues": [
                "Missing FinancialProduct schema on product pages",
                "LCP > 3.5s on mobile (target: <2.5s)",
                "No FAQPage schema on pillar content",
                "Missing author schema (E-E-A-T signal)",
            ],
            "warnings": [
                "Image alt tags missing on 23 posts",
                "Internal linking depth > 4 clicks on 8 pages",
            ],
        }


@tool
def backlink_profile(site_url: str) -> dict:
    """Fetch current backlink profile and Domain Rating."""
    if _is_mock(AHREFS_API_KEY):
        return {
            "is_mock": True,
            "source": "stub",
            "confidence": "low",
            "note": "Connect Ahrefs API for real backlink data.",
            "site_url": site_url,
            "domain_rating": 18,
            "total_backlinks": 142,
            "referring_domains": 34,
            "top_anchors": ["wealthstack", "financial planning", "retirement"],
        }


@tool
def featured_snippet_opportunities(site_url: str) -> dict:
    """Identify pages ranking positions 4–10 that can be optimized for featured snippets."""
    if _is_mock(SEMRUSH_API_KEY):
        return {
            "is_mock": True,
            "source": "stub",
            "confidence": "low",
            "note": "Connect Search Console + Semrush for real position data.",
            "opportunities": [
                {"query": "how to reduce taxes on investments", "position": 7, "snippet_type": "paragraph"},
                {"query": "estate planning checklist 2026", "position": 5, "snippet_type": "list"},
                {"query": "what is a family office", "position": 8, "snippet_type": "definition"},
            ],
        }


SEO_TOOLS = [
    keyword_research,
    competitor_gap_analysis,
    technical_seo_audit,
    backlink_profile,
    featured_snippet_opportunities,
]
