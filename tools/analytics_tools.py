"""
Analytics tools — stubs for GA4, Search Console, KPI dashboards.
"""

from langchain_core.tools import tool
from config import GA4_PROPERTY_ID, SEARCH_CONSOLE_SITE_URL


@tool
def get_traffic_report(period_days: int = 30) -> dict:
    """Fetch organic traffic metrics for the last N days."""
    if not GA4_PROPERTY_ID:
        return {
            "is_mock": True,
            "source": "stub",
            "note": "Connect GA4 Property ID for real traffic data.",
            "period_days": period_days,
            "organic_sessions": 3840,
            "organic_users": 3210,
            "avg_engagement_rate": 0.54,
            "top_pages": [
                {"page": "/retirement-planning-guide", "sessions": 820},
                {"page": "/tax-optimization-hnwi", "sessions": 610},
                {"page": "/estate-planning-checklist", "sessions": 480},
            ],
        }
    # TODO: from google.analytics.data_v1beta import BetaAnalyticsDataClient


@tool
def get_search_console_data(period_days: int = 28) -> dict:
    """Fetch impressions, clicks, CTR, and average position from Search Console."""
    if not SEARCH_CONSOLE_SITE_URL:
        return {
            "is_mock": True,
            "source": "stub",
            "note": "Connect Search Console site URL for real data.",
            "period_days": period_days,
            "total_clicks": 1240,
            "total_impressions": 48600,
            "avg_ctr": 0.0255,
            "avg_position": 22.4,
            "top_queries": [
                {"query": "hnw retirement planning", "clicks": 180, "position": 8.2},
                {"query": "tax optimization high income", "clicks": 140, "position": 11.5},
            ],
        }


@tool
def kpi_snapshot() -> dict:
    """Return current KPI snapshot against 12-month targets."""
    return {
        "is_mock": True,
        "source": "stub",
        "note": "Connect GA4 + Ahrefs + affiliate dashboard for real KPI data.",
        "current": {
            "organic_traffic_monthly": 3840,
            "domain_rating": 18,
            "featured_snippets": 4,
            "email_subscribers": 87,
            "monthly_revenue_usd": 0,
        },
        "targets_month_12": {
            "organic_traffic_monthly": 9600,  # +150%
            "domain_rating": 35,
            "featured_snippets": 80,
            "email_subscribers": 2000,
            "monthly_revenue_usd": 10000,
        },
        "progress_pct": {
            "organic_traffic": "40%",
            "domain_rating": "60%",
            "featured_snippets": "5%",
            "email_subscribers": "4%",
            "revenue": "0%",
        },
    }


@tool
def content_performance_report(top_n: int = 10) -> dict:
    """Identify top and bottom performing posts by organic sessions."""
    return {
        "is_mock": True,
        "source": "stub",
        "note": "Connect GA4 for real content performance data.",
        "top_performers": [
            {"title": "HNW Retirement Planning 2026", "sessions": 820, "action": "maintain"},
            {"title": "Tax Optimization for $500K+ Earners", "sessions": 610, "action": "refresh_q1"},
        ],
        "bottom_performers": [
            {"title": "Introduction to Wealth Management", "sessions": 42, "action": "merge_or_delete"},
            {"title": "Basic Budgeting Tips", "sessions": 18, "action": "redirect — off-niche"},
        ],
    }


ANALYTICS_TOOLS = [
    get_traffic_report,
    get_search_console_data,
    kpi_snapshot,
    content_performance_report,
]
