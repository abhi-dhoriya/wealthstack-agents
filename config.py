"""
Configuration and environment loading.
"""

import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")
OPENAI_TEMPERATURE: float = float(os.getenv("OPENAI_TEMPERATURE", "0.3"))

# Real API keys — empty = stub/mock mode
SEMRUSH_API_KEY: str = os.getenv("SEMRUSH_API_KEY", "")
AHREFS_API_KEY: str = os.getenv("AHREFS_API_KEY", "")
SURFER_SEO_API_KEY: str = os.getenv("SURFER_SEO_API_KEY", "")
GA4_PROPERTY_ID: str = os.getenv("GA4_PROPERTY_ID", "")
SEARCH_CONSOLE_SITE_URL: str = os.getenv("SEARCH_CONSOLE_SITE_URL", "https://wealthstack.us/")
ORIGINALITY_AI_KEY: str = os.getenv("ORIGINALITY_AI_KEY", "")
HARO_EMAIL: str = os.getenv("HARO_EMAIL", "")

MAX_ITERATIONS: int = int(os.getenv("MAX_ITERATIONS", "10"))
THREAD_ID: str = os.getenv("THREAD_ID", "wealthstack-session-1")


def get_tool_capabilities() -> dict[str, bool]:
    """Returns which tools have real API keys configured."""
    return {
        "semrush": bool(SEMRUSH_API_KEY),
        "ahrefs": bool(AHREFS_API_KEY),
        "surfer_seo": bool(SURFER_SEO_API_KEY),
        "ga4": bool(GA4_PROPERTY_ID),
        "search_console": bool(SEARCH_CONSOLE_SITE_URL),
        "originality_ai": bool(ORIGINALITY_AI_KEY),
        "haro": bool(HARO_EMAIL),
    }
