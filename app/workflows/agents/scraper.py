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


async def resource_scrapper_node(state: WorkflowState) -> dict:
    """
    Resource scrapper node.

    Reads configuration / URLs from state and dispatches to the
    appropriate scraping tools.  Returns a partial state update.
    """
    print("\n--- [Node: resource_scrapper] ---")
    # Extract structural input messages from LangGraph state
    target_url = None
    for msg in state.get("messages", []):
        content = getattr(msg, "content", msg.get("content", "") if isinstance(msg, dict) else "")
        if "http" in content:
            target_url = content
            break

    if not target_url:
        print("[!] No target URL found in state messages. skipping.")
        return {
            "scraped_data": {
                "fb": None,
                "instagram": None,
                "website": None,
                "trends": None,
            }
        }

    print(f"[*] Dispatching FB scraper for {target_url}...")
    try:
        fb_data = await fb_page_scrapper.ainvoke({"page_url": target_url})
    except Exception as e:
        print(f"[!] Error scraping Facebook: {e}")
        fb_data = None

    scraped_data: dict = {
        "fb": fb_data,
        "instagram": None,
        "website": None,
        "trends": None,
    }

    print(f"[*] Scrapping complete. Found data for: {[k for k,v in scraped_data.items() if v]}")
    return {"scraped_data": scraped_data}
