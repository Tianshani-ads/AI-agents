"""
Analyzer Agent node.

Uses an LLM (with tools) to analyse the scraped data and produce a
structured analysis result.  When the checker agent requests a revision,
this node is re-entered with feedback in state.checker_feedback.

Tools available to this agent:
  • date_tool  (from tools/analysis_tools.py)

The actual LLM binding is stubbed — replace `_build_llm()` with your real
LLM setup when ready.
"""
import os
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Rich components for beautiful terminal output
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich import print as rprint

from app.workflows.state import WorkflowState
from app.workflows.tools.analysis_tools import date_tool

# Initialize Rich Console
console = Console()

# Load environment variables
load_dotenv()

# All tools this agent can call (exposed for graph wiring / ToolNode)
ANALYZER_TOOLS = [date_tool]


def _build_llm():
    """
    Return a tool-bound Gemini LLM.
    """
    api_key = os.getenv("google_api_key")
    if not api_key:
        raise ValueError("google_api_key not found in environment variables")
    
    return ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite-preview",
        google_api_key=api_key,
        temperature=0.2
    ).bind_tools(ANALYZER_TOOLS)


def analyzer_agent_node(state: WorkflowState) -> dict:
    """
    Analyzer agent node with enhanced terminal logging.
    """
    # --- UI: Header ---
    console.print("\n")
    console.print(Panel.fit("[bold reverse magenta] 🧠 NODE: ANALYZER AGENT [/bold reverse magenta]", border_style="magenta"))

    scraped_data = state.get("scraped_data", {})
    feedback = state.get("checker_feedback", "")
    revision_count = state.get("revision_count", 0)
    post_description = state.get("post_description")
    product_image = state.get("product_image")

    # --- UI: Context Table ---
    context_table = Table(title="Analysis Context", show_header=True, header_style="bold magenta")
    context_table.add_column("Field", style="dim")
    context_table.add_column("Content")
    
    if post_description:
        context_table.add_row("User Description", post_description)
    if product_image:
        context_table.add_row("Product Image", product_image)
    if revision_count > 0:
        context_table.add_row("Revision Count", str(revision_count))
    if feedback:
        context_table.add_row("Checker Feedback", f"[bold red]{feedback}[/bold red]")
    
    console.print(context_table)

    # Build the prompt message
    prompt_text = (
        "You are an expert social media and marketing analyst. "
        "Your task is to analyze the following scraped data from a Facebook page or website.\n\n"
    )
    
    if post_description:
        prompt_text += f"USER'S POST DESCRIPTION/GOAL: {post_description}\n\n"
    
    if product_image:
        prompt_text += f"USER'S PRODUCT IMAGE: {product_image}\n\n"

    prompt_text += (
        "Please provide a comprehensive analysis covering:\n"
        "1. **Page Context**: What is this page about? What is its primary mission or purpose?\n"
        "2. **Niche Identification**: Identify the specific niche this page operates in (e.g., Luxury Fashion, Tech Gadgets, Health & Wellness).\n"
        "3. **Style Analysis**: Analyze the visual and messaging style. What is the tone (e.g., professional, playful, aggressive, elegant)? "
        "How do they present their content?\n"
        "4. **Product Information**: Extract details about any products or services mentioned. Include names, features, and pricing if available.\n"
        "5. **Audience Engagement**: Based on the posts, who is the target audience?\n\n"
        f"Scraped data: {scraped_data}\n\n"
        "Return your analysis in a structured format with clear headings."
    )
    if feedback:
        prompt_text += f"\n\nChecker feedback (revision #{revision_count}): {feedback}"

    from langchain_core.messages import HumanMessage
    messages = state.get("messages", []) + [HumanMessage(content=prompt_text)]

    # --- LLM Invocation ---
    with console.status("[bold green]Agent is analyzing scraped data...", spinner="dots"):
        llm = _build_llm()
        response = llm.invoke(messages)
    
    analysis_result: dict = {
        "summary": response.content,
        "revision": revision_count,
        "status": "ready"
    }

    # Ensure content is a string (Gemini can return a list of parts)
    display_content = response.content
    if isinstance(display_content, list):
        display_content = "".join([part.get("text", "") if isinstance(part, dict) else str(part) for part in display_content])
    
    # --- UI: Final Analysis Result ---
    console.print(Panel(
        display_content,
        title="[bold green]Analysis Complete[/bold green]",
        border_style="green",
        padding=(1, 2)
    ))
    console.print("[bold blue]✓[/bold blue] Analysis state updated.\n")

    return {
        "messages": messages,
        "analysis_result": analysis_result,
        "last_node": "analyzer_agent",
    }
