"""
Workflow entrypoint / runner.

Import and invoke `run_workflow` from your FastAPI routes or scripts.
"""
from __future__ import annotations

from typing import Any

from app.workflows.graph import graph
from app.workflows.state import WorkflowState


async def run_workflow(initial_input: dict[str, Any]) -> WorkflowState:
    """
    Execute the full agentic workflow and return the final state.

    Args:
        initial_input: A dict that seeds the WorkflowState.  At minimum
                       you should supply any inputs the resource_scrapper
                       node needs (e.g. URLs, topic keywords).

    Returns:
        The final WorkflowState after the graph reaches END.

    Example::

        from app.workflows.main import run_workflow

        result = await run_workflow({
            "messages": [],
            "scraped_data": {},
            "analysis_result": {},
            "template_data": {},
            "generated_content": {},
            "review_status": "",
            "checker_feedback": "",
            "revision_count": 0,
            "post_result": {},
        })
        print(result["post_result"])
    """
    # Provide sensible defaults for every key in WorkflowState so that
    # callers only have to supply the fields they care about.
    defaults: WorkflowState = {
        "messages": [],
        "scraped_data": {},
        "analysis_result": {},
        "template_data": {},
        "generated_content": {},
        "review_status": "",
        "checker_feedback": "",
        "revision_count": 0,
        "post_result": {},
    }
    defaults.update(initial_input)  # type: ignore[typeddict-item]

    final_state: WorkflowState = await graph.ainvoke(defaults)
    return final_state



