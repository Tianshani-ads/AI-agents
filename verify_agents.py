import asyncio
import os
from dotenv import load_dotenv
from app.workflows.agents.analyzer import analyzer_agent_node
from app.workflows.agents.template_builder import template_builder_agent_node
from langchain_core.messages import HumanMessage

load_dotenv()

async def verify():
    print("=== Agent Verification Test [VERBOSE] ===")
    
    # Mock state
    initial_state = {
        "messages": [HumanMessage(content="https://www.facebook.com/zuck")],
        "product_image": "https://example.com/luxury_watch.jpg",
        "post_description": "I want a post about a new luxury watch with a focus on elegance and timeless style.",
        "scraped_data": {
            "fb": {
                "url": "https://www.facebook.com/zuck",
                "page_name": "Mark Zuckerberg",
                "posts_count": 2,
                "posts": [
                    {"id": 1, "text": "Metaphysical reflections on the future of VR..."},
                    {"id": 2, "text": "Family time at the ranch."}
                ]
            }
        },
        "analysis_result": {},
        "template_data": {},
        "generated_content": {},
        "review_status": "",
        "checker_feedback": "",
        "revision_count": 0,
        "post_result": {},
    }

    print("\n--- Testing analyzer_agent_node [START] ---")
    try:
        result_analyzer = analyzer_agent_node(initial_state)
        print(f"--- Testing analyzer_agent_node [DONE] ---")
        print(f"Analysis result summary: {result_analyzer['analysis_result']['summary'][:200]}...")
        
        # Update state with analysis result
        state_after_analyzer = {**initial_state, **result_analyzer}
        
        print("\n--- Testing template_builder_agent_node [START] ---")
        result_template = template_builder_agent_node(state_after_analyzer)
        print(f"--- Testing template_builder_agent_node [DONE] ---")
        print(f"Template built text: {result_template['template_data']['text'][:200]}...")
        print(f"Template media: {result_template['template_data']['media']}")
    except Exception as e:
        print(f"ERROR during node execution: {e}")

if __name__ == "__main__":
    asyncio.run(verify())
