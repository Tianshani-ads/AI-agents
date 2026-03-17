"""
Resource Scrapper node.

Responsible for gathering raw data from external sources (Facebook, Instagram,
websites, trend APIs).  The node itself is a plain function — no LLM call is
needed here because it just orchestrates tool calls deterministically.

The actual tool implementations live in tools/scrape_tools.py.
"""
from __future__ import annotations

from app.workflows.state import WorkflowState
from app.workflows.tools.scrape_tools import (
    fb_page_scrapper,
    insta_scrapper,
    website_scrapper,
    recent_trend_tool,
)

# All tools this node can call (exposed for graph wiring)
SCRAPER_TOOLS = [
    fb_page_scrapper,
    insta_scrapper,
    website_scrapper,
    recent_trend_tool,
]


def resource_scrapper_node(state: WorkflowState) -> dict:
    """
    Resource scrapper node.

    Reads configuration / URLs from state and dispatches to the
    appropriate scraping tools.  Returns a partial state update.

    NOTE: Tool logic is NOT yet implemented — this node acts as a
    structural placeholder that wires inputs → outputs correctly.
    """
    # Placeholder: in the real implementation you would call the tools and
    # merge their results into scraped_data.
    scraped_data: dict = {
        "fb": None,
        "instagram": None,
        "website": None,
        "trends": None,
    }

    return {"scraped_data": scraped_data}
