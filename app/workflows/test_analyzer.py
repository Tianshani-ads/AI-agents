import asyncio
import os
from dotenv import load_dotenv
from app.workflows.agents.analyzer import analyzer_agent_node
from langchain_core.messages import HumanMessage

# Load environment variables
load_dotenv()

async def test_analyzer():
    print("--- Testing Analyzer Agent with Gemini ---")
    
    # Mock state with some sample Facebook data
    state = {
        "messages": [HumanMessage(content="https://www.facebook.com/ExamplePage")],
        "scraped_data": {
            "fb": [
                {
                    "url": "https://www.facebook.com/ExamplePage",
                    "page_name": "Eco-Friendly Living",
                    "posts_count": 5,
                    "posts": [
                        {"text": "Check out our new bamboo toothbrushes! Sustainable and stylish.", "images": []},
                        {"text": "Why composting matters for our planet. #zerowaste", "images": []},
                        {"text": "New arrival: Organic cotton tote bags with unique designs.", "images": []},
                        {"text": "Join our community beach cleanup next Saturday!", "images": []},
                        {"text": "5 tips for reducing plastic in your kitchen.", "images": []}
                    ]
                }
            ]
        },
        "analysis_result": {},
        "revision_count": 0,
        "checker_feedback": ""
    }
    
    try:
        result = analyzer_agent_node(state)
        print("\n--- Analysis Result ---")
        print(result["analysis_result"]["summary"])
    except Exception as e:
        print(f"Error during analysis: {e}")

if __name__ == "__main__":
    asyncio.run(test_analyzer())
