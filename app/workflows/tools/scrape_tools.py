"""
Scraping-related tool stubs.

These are registered with the resource-scrapper node and the analyzer agent.
Implement the actual logic inside each function body when ready.
"""
from langchain_core.tools import tool


# ── resource-scrapper tools ────────────────────────────────────────────────

@tool
def fb_page_scrapper(page_url: str) -> dict:
    """Scrape a Facebook page and return its posts/metadata."""
    raise NotImplementedError("fb_page_scrapper is not yet implemented")


@tool
def insta_scrapper(profile_url: str) -> dict:
    """Scrape an Instagram profile and return posts/metadata."""
    raise NotImplementedError("insta_scrapper is not yet implemented")


@tool
def website_scrapper(website_url: str) -> dict:
    """Scrape a generic website and return its content."""
    raise NotImplementedError("website_scrapper is not yet implemented")


@tool
def recent_trend_tool(topic: str) -> dict:
    """Fetch the most recent trends related to a given topic."""
    raise NotImplementedError("recent_trend_tool is not yet implemented")
