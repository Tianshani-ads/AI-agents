"""
Resource Scrapper node.

Responsible for gathering raw data from external sources (Facebook, Instagram,
websites, trend APIs).  The node itself is a plain function — no LLM call is
needed here because it just orchestrates tool calls deterministically.

The actual tool implementations live in tools/scrape_tools.py.
"""
from __future__ import annotations

# Rich components for beautiful terminal output
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from app.workflows.state import WorkflowState
from app.workflows.tools.scrape_tools import (
    fb_page_scrapper,
    insta_scrapper,
    website_scrapper,
    recent_trend_tool,
)

# Initialize Rich Console
console = Console()

# All tools this node can call (exposed for graph wiring)
SCRAPER_TOOLS = [
    fb_page_scrapper,
    insta_scrapper,
    website_scrapper,
    recent_trend_tool,
]


async def resource_scrapper_node(state: WorkflowState) -> dict:
    """
    Resource scrapper node with enhanced terminal logging.
    """
    # --- UI: Header ---
    console.print("\n")
    console.print(Panel.fit("[bold reverse blue] 🔍 NODE: RESOURCE SCRAPER [/bold reverse blue]", border_style="blue"))

    # Extract structural input messages from LangGraph state
    target_url = None
    for msg in state.get("messages", []):
        content = getattr(msg, "content", msg.get("content", "") if isinstance(msg, dict) else "")
        if "http" in content:
            target_url = content
            break

    if not target_url:
        console.print("[bold red][!] No target URL found in state messages. Skipping.[/bold red]")
        return {
            "scraped_data": {
                "fb": None,
                "instagram": None,
                "website": None,
                "trends": None,
            }
        }

    # --- UI: Target Info ---
    console.print(f"[bold blue]Target URL:[/bold blue] {target_url}")
    
    scraped_data: dict = {
        "fb": None,
        "instagram": None,
        "website": None,
        "trends": None,
    }

    with console.status(f"[bold green]Dispatching FB scraper for {target_url}...", spinner="earth"):
        try:
            fb_data = await fb_page_scrapper.ainvoke({"page_url": target_url})
            scraped_data["fb"] = fb_data
        except Exception as e:
            console.print(f"[bold red][!] Error scraping Facebook: {e}[/bold red]")

    # --- UI: Summary Table ---
    summary_table = Table(title="Scraping Results Summary", show_header=True, header_style="bold green")
    summary_table.add_column("Source", style="cyan")
    summary_table.add_column("Status", justify="center")
    summary_table.add_column("Details")

    for source, data in scraped_data.items():
        status = "[bold green]✅ Success[/bold green]" if data else "[bold yellow]⚪ Skipped/Failed[/bold yellow]"
        details = f"Found {len(data)} items" if isinstance(data, list) else "N/A"
        summary_table.add_row(source.upper(), status, details)

    console.print(summary_table)
    console.print("[bold blue]✓[/bold blue] Scrapper state updated.\n")

    return {
        "scraped_data": scraped_data,
        "last_node": "resource_scrapper"
    }
