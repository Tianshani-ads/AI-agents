from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import uuid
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
    product_image: str | None = None
    thread_id: str | None = None

class ResumeRequest(BaseModel):
    thread_id: str
    approved: bool
    feedback: str | None = None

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
            "product_image": request.product_image,
            "post_description": request.description,
            "scraped_data": {},
            "analysis_result": {},
            "template_data": {},
            "generated_content": {},
            "review_status": "",
            "checker_feedback": "",
            "revision_count": 0,
            "post_result": {},
        }
        
        # Generate thread_id if not provided
        thread_id = request.thread_id or str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        
        print(f"\n>>> [FastAPI] Starting Agentic Flow (thread: {thread_id})")
        
        # Invoke the LangGraph workflow
        result_state = await graph.ainvoke(initial_state, config=config)
        
        print(">>> [FastAPI] Flow execution paused or complete.\n")
        
        # Check if the flow is waiting for human review
        state_info = await graph.aget_state(config)
        is_waiting = len(state_info.next) > 0
        
        # Filter out 'messages' from the final response to keep the payload clean
        response_data = {k: v for k, v in result_state.items() if k != "messages"}
        
        return {
            "status": "waiting_for_review" if is_waiting else "success", 
            "thread_id": thread_id,
            "url": request.url,
            "platform": request.platform,
            "flow_results": response_data
        }
        
    except Exception as e:
        print(f"[!] API Error (run_flow): {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/resume_flow")
async def resume_flow(request: ResumeRequest):
    try:
        config = {"configurable": {"thread_id": request.thread_id}}
        
        # Update the state with the user's decision
        await graph.aupdate_state(
            config,
            {
                "user_approval": request.approved,
                "user_feedback": request.feedback or ""
            }
        )
        
        print(f"\n>>> [FastAPI] Resuming Flow (thread: {request.thread_id}, approved: {request.approved})")
        
        # Resume execution (passing None as input starts from the current state)
        result_state = await graph.ainvoke(None, config=config)
        
        # Check if it paused again or finished
        state_info = await graph.aget_state(config)
        is_waiting = len(state_info.next) > 0
        
        response_data = {k: v for k, v in result_state.items() if k != "messages"}
        
        return {
            "status": "waiting_for_review" if is_waiting else "success",
            "thread_id": request.thread_id,
            "flow_results": response_data
        }
        
    except Exception as e:
        print(f"[!] API Error (resume_flow): {e}")
        raise HTTPException(status_code=500, detail=str(e))