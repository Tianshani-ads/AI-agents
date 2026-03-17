"""
Content-generation tool stubs.

These are registered with the template-builder agent.
Implement the actual logic inside each function body when ready.
"""
from langchain_core.tools import tool


# ── template-builder tools ─────────────────────────────────────────────────

@tool
def text_generator_tool(prompt: str) -> str:
    """Generate text content based on a prompt."""
    raise NotImplementedError("text_generator_tool is not yet implemented")


@tool
def prompt_to_gen_image_video_tool(prompt: str, media_type: str = "image") -> dict:
    """
    Generate an image or video from a text prompt.

    Args:
        prompt: Description of the media to generate.
        media_type: One of "image" or "video".

    Returns:
        A dict with at least {"url": str, "type": str}.
    """
    raise NotImplementedError("prompt_to_gen_image_video_tool is not yet implemented")


@tool
def template_chooser_tool(context: dict) -> dict:
    """
    Select the best template for the given content context.

    Returns a dict with at least {"template_id": str, "template_name": str}.
    """
    raise NotImplementedError("template_chooser_tool is not yet implemented")
