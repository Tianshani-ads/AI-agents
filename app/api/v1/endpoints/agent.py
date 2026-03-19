from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from langchain_core.messages import HumanMessage

# Import your graph/logic here
# from app.services.langgraph_agent import agent_executor
from app.workflows.graph import graph

router = APIRouter()

# --- Models ---

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    message: str

class FlowRequest(BaseModel):
    # Setting = None makes these fields optional in the JSON body
    url: str | None = None
    platform: str | None = None
    description: str | None = None

# --- Endpoints ---

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        # result = await agent_executor.ainvoke({"input": request.message})
        # return ChatResponse(message=result["response"])
        pass # Placeholder for your commented out logic
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/run_flow")
async def run_flow(request: FlowRequest):
    try:
        # Handle the case where url might be None to avoid errors in HumanMessage
        message_content = request.url if request.url else "No URL provided"
        
        initial_state = {
            "messages": [HumanMessage(content=message_content)],
            "scraped_data": {},
            "analysis_result": {},
            "template_data": {},
            "generated_content": {},
            "review_status": "",
            "checker_feedback": "",
            "revision_count": 0,
            "post_result": {},
        }
        
        print(f"\n>>> [FastAPI] Starting Agentic Flow for URL: {request.url}")
        
        # Invoke the LangGraph workflow
        result_state = await graph.ainvoke(initial_state)
        
        print(">>> [FastAPI] Flow complete.\n")
        
        # Filter out 'messages' from the final response to keep the payload clean
        response_data = {k: v for k, v in result_state.items() if k != "messages"}
        
        return {
            "status": "success", 
            "url": request.url,
            "platform": request.platform,
            "flow_results": response_data
        }
        
    except Exception as e:
        print(f"[!] API Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))