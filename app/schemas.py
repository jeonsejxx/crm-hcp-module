from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class InteractionCreate(BaseModel):
    hcp_name: str
    hcp_specialty: Optional[str] = None
    hcp_hospital: Optional[str] = None
    interaction_type: str = "meeting"
    interaction_date: Optional[datetime] = None
    summary: Optional[str] = None
    key_insights: Optional[str] = None
    next_steps: Optional[str] = None
    sentiment: Optional[str] = "neutral"
    products_discussed: Optional[list] = []

class InteractionResponse(InteractionCreate):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ChatMessage(BaseModel):
    message: str
    conversation_history: Optional[list] = []

class ChatResponse(BaseModel):
    reply: str
    extracted_data: Optional[dict] = None
    action: str