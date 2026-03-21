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

def _build_text_generation_prompt(analysis_result: dict, post_description: str, product_image: str) -> str:
    """
    Build a specialized prompt for generating engaging post title and text
    that perfectly matches the page style and product characteristics.
    """
    prompt = (
        "You are an expert copywriter and social media strategist specializing in creating viral, "
        "highly engaging social media content.\n\n"
        
        "YOUR TASK: Create the perfect post title and body text that will resonate with the target audience, "
        "align with the page's voice/style, and highlight the product's unique value proposition.\n\n"
        
        "=== PAGE & NICHE ANALYSIS ===\n"
        f"{json.dumps(analysis_result, indent=2)}\n\n"
        
        "=== PRODUCT/OFFER DETAILS ===\n"
        f"Description: {post_description}\n"
        f"Product Visual: {product_image}\n\n"
        
        "=== CONTENT REQUIREMENTS ===\n"
        "1. TITLE (hook): Compelling 5-12 word title that stops the scroll\n"
        "2. BODY TEXT: 2-3 paragraphs that:\n"
        "   - Mirror the tone/style of top posts in this niche (based on analysis)\n"
        "   - Speak directly to the audience's pain points or desires\n"
        "   - Highlight the unique benefit of the product\n"
        "   - Include soft CTA or engagement elements\n"
        "3. HASHTAGS: 5-8 relevant hashtags specific to this niche\n\n"
        
        "=== BRAND/STYLE GUIDELINES ===\n"
        f"- Audience tone: {analysis_result.get('tone_style', 'Professional and engaging')}\n"
        f"- Content category: {analysis_result.get('content_category', 'General')}\n"
        f"- Common themes: {json.dumps(analysis_result.get('popular_themes', []), indent=2)}\n\n"
        
        "=== OUTPUT FORMAT ===\n"
        "Respond with ONLY valid JSON:\n"
        "{\n"
        '  "title": "Your catchy title here",\n'
        '  "body": "Your full body text here",\n'
        '  "hashtags": ["tag1", "tag2", ...],\n'
        '  "reasoning": "Brief explanation of why this will resonate"\n'
        "}"
    )
    return prompt


def _build_image_generation_prompt(analysis_result: dict, post_description: str, product_image: str) -> str:
    """
    Build a specialized prompt for generating detailed image/video generation instructions
    that create visually stunning assets matching the product and niche aesthetic.
    """
    prompt = (
        "You are an expert creative director specializing in generating detailed visual briefs "
        "for AI image and video generation tools.\n\n"
        
        "YOUR TASK: Create precise, evocative descriptions for image/video generation that will produce "
        "stunning, on-brand visuals matching the product and niche aesthetic.\n\n"
        
        "=== NICHE VISUAL STYLE ANALYSIS ===\n"
        f"{json.dumps(analysis_result, indent=2)}\n\n"
        
        "=== PRODUCT DETAILS ===\n"
        f"Product Description: {post_description}\n"
        f"Reference Image: {product_image}\n\n"
        
        "=== VISUAL GENERATION BRIEF ===\n"
        "Create two generation prompts:\n\n"
        
        "1. IMAGE PROMPT:\n"
        "   - Professional studio quality aesthetic matching the niche\n"
        "   - Color palette: {analyze from niche analysis}\n"
        "   - Composition: Product-focused with lifestyle/context elements\n"
        "   - Style: {based on analysis_result['visual_style']}\n"
        "   - Lighting: Professional and flattering\n"
        "   - Include: Product, audience context, brand elements\n\n"
        
        "2. VIDEO PROMPT (30-60 second reel concept):\n"
        "   - Hook (first 3 seconds): Immediate visual attraction\n"
        "   - Middle (3-15 seconds): Product showcase with transformation/benefit\n"
        "   - Close (15+ seconds): CTA and visual resolution\n"
        "   - Transitions: Smooth, modern, platform-appropriate\n"
        "   - Audio cues (describe): Trending sounds from this niche\n\n"
        
        "=== AESTHETIC REQUIREMENTS ===\n"
        f"- Visual trend: {analysis_result.get('visual_trends', 'Modern and clean')}\n"
        f"- Dominant colors: {json.dumps(analysis_result.get('color_palette', []), indent=2)}\n"
        f"- Audience demographics: {json.dumps(analysis_result.get('audience_demographics', {}), indent=2)}\n\n"
        
        "=== OUTPUT FORMAT ===\n"
        "Respond with ONLY valid JSON:\n"
        "{\n"
        '  "image_prompt": "Detailed image generation prompt here (150-200 words)",\n'
        '  "video_prompt": "Detailed video generation prompt here (200-300 words)",\n'
        '  "visual_reasoning": "Why this aesthetic matches the niche and product",\n'
        '  "color_notes": "Key color palette and why"\n'
        "}"
    )
    return prompt


def template_builder_agent_node(state: WorkflowState) -> dict:
    """
    Template builder agent node with enhanced terminal logging and dual-prompt strategy.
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

    # --- Build Two Specialized Prompts ---
    text_prompt = _build_text_generation_prompt(analysis_result, post_description, product_image)
    image_video_prompt = _build_image_generation_prompt(analysis_result, post_description, product_image)
    
    # --- Create collaborative prompt for template chooser ---
    prompt_text = (
        "You are a creative director orchestrating the creation of perfect social media content.\n\n"
        "=== STAGE 1: POST TEXT & TITLE ===\n"
        f"{text_prompt}\n\n"
        
        "=== STAGE 2: VISUAL ASSETS (Image/Video) ===\n"
        f"{image_video_prompt}\n\n"
        
        "=== YOUR INSTRUCTIONS ===\n"
        "1. First, generate the perfect post text and title using the text generation strategy\n"
        "2. Then, generate detailed visual prompts for matching image/video assets\n"
        "3. Use the provided tools to create each component\n"
        "4. Ensure all outputs work together as a cohesive, high-converting post"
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