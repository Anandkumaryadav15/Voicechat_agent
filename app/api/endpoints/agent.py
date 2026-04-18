from typing import Dict
from fastapi import APIRouter
from pydantic import BaseModel
from app.services.agent import VoiceAgent

router = APIRouter()
voice_agent = VoiceAgent()

class QueryRequest(BaseModel):
    session_id: str
    text: str

@router.post("/process-query")
async def process_query(request: QueryRequest):
    """
    Test endpoint to process text queries manually without telephony/STT overhead.
    """
    response_text = await voice_agent.generate_response(
        session_id=request.session_id,
        user_input=request.text
    )
    
    return {"response": response_text}
