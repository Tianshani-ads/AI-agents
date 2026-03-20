import os
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

# Rich components for beautiful terminal output
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich import print as rprint

from app.workflows.state import WorkflowState
from app.workflows.tools.generation_tools import (
    prompt_to_gen_image_video_tool,
    template_chooser_tool,
    text_generator_tool,
)

# Initialize Rich Console
console = Console()

load_dotenv()

TEMPLATE_BUILDER_TOOLS = [
    text_generator_tool,
    prompt_to_gen_image_video_tool,
    template_chooser_tool,
]

def _build_llm():
    api_key = os.getenv("google_api_key")
    if not api_key:
        raise ValueError("google_api_key not found in environment variables")
    
    return ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite-preview",
        google_api_key=api_key,
        temperature=0.7 
    ).bind_tools(TEMPLATE_BUILDER_TOOLS)

def template_builder_agent_node(state: WorkflowState) -> dict:
    """
    Template builder agent node with enhanced terminal logging.
    """
    # --- UI: Header ---
    console.print("\n")
    console.print(Panel.fit("[bold reverse cyan] 🤖 NODE: TEMPLATE BUILDER [/bold reverse cyan]", border_style="cyan"))

    analysis_result = state.get("analysis_result", {})
    post_description = state.get("post_description", "No description provided.")
    product_image = state.get("product_image", "No image provided.")

    # --- UI: Input Data Table ---
    input_table = Table(title="Input Context", show_header=True, header_style="bold magenta")
    input_table.add_column("Field", style="dim", width=20)
    input_table.add_column("Content")
    
    input_table.add_row("Post Description", post_description[:100] + "..." if len(post_description) > 100 else post_description)
    input_table.add_row("Product Image", str(product_image))
    console.print(input_table)

    # Display Analysis Result as Highlighted JSON
    console.print("[bold yellow]Analysis Result Detail:[/bold yellow]")
    analysis_json = json.dumps(analysis_result, indent=2)
    console.print(Syntax(analysis_json, "json", theme="monokai", background_color="default"))

    # --- Prompt Construction ---
    prompt_text = (
        "You are a creative content creator and social media manager. "
        "Your goal is to create a high-quality post template.\n\n"
        "Be as short as possible. "
    )   
    
    if post_description:
        prompt_text += f"USER'S POST GOAL/DESCRIPTION: {post_description}\n\n"
    if product_image:
        prompt_text += f"USER'S PRODUCT IMAGE: {product_image}\n\n"

    prompt_text += (
        f"ANALYSIS OF THE PAGE/NICHE: {analysis_result}\n\n"
        "1. Choose a Template | 2. Generate Post Text | 3. Generate Assets\n"
        "Use the available tools to finalize your decisions."
    )

    messages = state.get("messages", []) + [HumanMessage(content=prompt_text)]

    # --- LLM Invocation ---
    with console.status("[bold green]Agent is thinking and calling tools...", spinner="dots"):
        llm = _build_llm()
        response = llm.invoke(messages)
    
    # --- UI: Display Tool Calls (If any) ---
    if response.tool_calls:
        for tool in response.tool_calls:
            console.print(Panel(
                f"[bold white]Tool:[/bold white] [green]{tool['name']}[/green]\n"
                f"[bold white]Args:[/bold white] {json.dumps(tool['args'], indent=2)}",
                title="🔧 Tool Call Detected",
                border_style="orange3"
            ))

    # --- UI: Final LLM Text Content ---
    if response.content:
        # Ensure content is a string (Gemini can return a list of parts)
        display_content = response.content
        if isinstance(display_content, list):
            display_content = "".join([part.get("text", "") if isinstance(part, dict) else str(part) for part in display_content])
            
        console.print(Panel(
            display_content,
            title="[bold green]LLM Final Copy[/bold green]",
            border_style="green",
            padding=(1, 2)
        ))

    template_data: dict = {
        "template_id": "standard_fb_post_001",
        "text": response.content,
        "media": {"type": "image", "url": product_image} if product_image else {"type": "image", "url": "https://example.com/generated_asset.png"},
        "analysis_ref": str(analysis_result.get("summary", ""))[:100]
    }
    
    console.print("[bold blue]✓[/bold blue] Template state updated.\n")

    return {
        "messages": messages + [response],
        "template_data": template_data,
        "last_node": "template_builder_agent",
    }