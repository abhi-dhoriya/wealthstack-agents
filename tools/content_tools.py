"""
Content tools — stubs for Frase, Surfer SEO, Originality.ai.
"""

from langchain_core.tools import tool
from config import SURFER_SEO_API_KEY, ORIGINALITY_AI_KEY


@tool
def generate_content_brief(topic: str, target_keyword: str, word_count: int = 2500) -> dict:
    """Generate a structured content brief with outline, target keywords, and NLP terms."""
    return {
        "is_mock": True,
        "source": "stub",
        "note": "Connect Frase or Surfer SEO API for real NLP-optimized briefs.",
        "topic": topic,
        "target_keyword": target_keyword,
        "recommended_word_count": word_count,
        "outline": [
            f"H1: {topic} — Complete 2026 Guide",
            "H2: What Is [Topic] and Why It Matters for HNWIs",
            "H2: Key Strategies (with subsections per strategy)",
            "H2: Common Mistakes to Avoid",
            "H2: How to Get Started",
            "H2: FAQ",
        ],
        "secondary_keywords": [
            f"{target_keyword} strategies",
            f"best {target_keyword} 2026",
            f"{target_keyword} for high net worth individuals",
        ],
        "nlp_terms": ["fiduciary", "tax-advantaged", "qualified accounts", "estate planning"],
    }


@tool
def seo_content_score(content: str, target_keyword: str) -> dict:
    """Score content against Surfer SEO criteria."""
    if not SURFER_SEO_API_KEY:
        return {
            "is_mock": True,
            "source": "stub",
            "note": "Connect Surfer SEO API for real content scoring.",
            "score": 68,
            "target_score": 70,
            "improvements": [
                "Add 3 more mentions of target keyword",
                "Increase content length by ~300 words",
                "Add an FAQ section with 5+ questions",
                "Include more NLP terms: 'portfolio rebalancing', 'tax-loss harvesting'",
            ],
        }


@tool
def ai_detection_check(content: str) -> dict:
    """Check content for AI detection risk using Originality.ai."""
    if not ORIGINALITY_AI_KEY:
        return {
            "is_mock": True,
            "source": "stub",
            "note": "Connect Originality.ai API key for real detection check.",
            "ai_probability": 0.72,
            "human_probability": 0.28,
            "verdict": "High AI probability — humanize before publishing",
            "suggestions": [
                "Add first-person expert anecdotes",
                "Include specific client case studies (anonymized)",
                "Vary sentence length and structure more",
                "Add contrarian viewpoints",
            ],
        }


@tool
def content_calendar_builder(posts_per_week: int, weeks: int, pillars: list) -> dict:
    """Build a structured content calendar with topic, keyword, and intent mapping."""
    calendar = []
    intent_cycle = ["informational", "commercial", "informational", "trend"]
    for week in range(1, weeks + 1):
        for post_num in range(1, posts_per_week + 1):
            pillar = pillars[(week - 1) % len(pillars)]
            intent = intent_cycle[(week + post_num) % len(intent_cycle)]
            calendar.append({
                "week": week,
                "post": post_num,
                "pillar": pillar,
                "suggested_title": f"[Draft] {pillar} — Part {week}.{post_num}",
                "intent": intent,
                "status": "planned",
            })
    return {
        "is_mock": False,
        "source": "generated",
        "posts_per_week": posts_per_week,
        "total_posts": len(calendar),
        "calendar": calendar[:20],  # return first 20 for brevity
    }


CONTENT_TOOLS = [
    generate_content_brief,
    seo_content_score,
    ai_detection_check,
    content_calendar_builder,
]
