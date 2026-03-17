from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.langgraph_agent import agent_executor

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    message: str

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        result = await agent_executor.ainvoke({"input": request.message})
        return ChatResponse(message=result["response"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
