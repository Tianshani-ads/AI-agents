"""
Shared state definition for the agentic workflow.
All agents read from and write to this typed state dict.
"""
from __future__ import annotations

from typing import Annotated, Any

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class WorkflowState(TypedDict):
    # ── messaging ──────────────────────────────────────────────────────────
    # Human / AI messages accumulated across the whole graph run.
    # `add_messages` is a reducer that appends instead of overwriting.
    messages: Annotated[list, add_messages]
    
    # ── user inputs ────────────────────────────────────────────────────────
    # Optional image provider by the user.
    product_image: str | None
    # Optional description of the desired post style/context.
    post_description: str | None

    # ── scraping stage ─────────────────────────────────────────────────────
    # Raw data gathered by the resource scrapper node.
    scraped_data: dict[str, Any]

    # ── analysis stage ─────────────────────────────────────────────────────
    # Structured analysis produced by the analyzer agent.
    analysis_result: dict[str, Any]

    # ── template-builder stage ─────────────────────────────────────────────
    # Template metadata (e.g. chosen template id, prompt text, image prompt).
    template_data: dict[str, Any]

    # ── executor stage ─────────────────────────────────────────────────────
    # Content produced by the executor (generated text, image refs, etc.).
    generated_content: dict[str, Any]

    # ── checker stage ──────────────────────────────────────────────────────
    # "approved" | "needs_revision"
    review_status: str
    # Feedback written by the checker agent when revision is needed.
    checker_feedback: str
    # How many revision loops have been completed.
    revision_count: int

    # ── interactivity ──────────────────────────────────────────────────────
    # Whether the user approved the last node's output.
    user_approval: bool
    # Optional feedback from the user.
    user_feedback: str
    # Name of the last node executed (for routing).
    last_node: str

    # ── post stage ─────────────────────────────────────────────────────────
    # Result / confirmation of the post action.
    post_result: dict[str, Any]
