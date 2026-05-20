from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List

from app.database import get_db, Interaction
from app.schemas import InteractionCreate, InteractionResponse, ChatMessage, ChatResponse
from app.agent import process_chat_message

app = FastAPI(title="AI-First CRM - HCP Module")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/interactions", response_model=InteractionResponse)
def create_interaction(interaction: InteractionCreate, db: Session = Depends(get_db)):
    db_interaction = Interaction(
        hcp_name=interaction.hcp_name,
        hcp_specialty=interaction.hcp_specialty,
        hcp_hospital=interaction.hcp_hospital,
        interaction_type=interaction.interaction_type,
        interaction_date=interaction.interaction_date or datetime.now(),
        summary=interaction.summary,
        key_insights=interaction.key_insights,
        next_steps=interaction.next_steps,
        sentiment=interaction.sentiment,
        products_discussed=interaction.products_discussed
    )
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)
    return db_interaction

@app.get("/api/interactions", response_model=List[InteractionResponse])
def get_interactions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Interaction).offset(skip).limit(limit).all()

@app.get("/api/interactions/{interaction_id}", response_model=InteractionResponse)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction

@app.put("/api/interactions/{interaction_id}", response_model=InteractionResponse)
def update_interaction(interaction_id: int, interaction: InteractionCreate, db: Session = Depends(get_db)):
    db_interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not db_interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    
    for key, value in interaction.dict().items():
        setattr(db_interaction, key, value)
    
    db.commit()
    db.refresh(db_interaction)
    return db_interaction

@app.delete("/api/interactions/{interaction_id}")
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    db_interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not db_interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(db_interaction)
    db.commit()
    return {"message": "Interaction deleted"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    result = await process_chat_message(message.message, message.conversation_history)
    return ChatResponse(
        reply=result["reply"],
        extracted_data=result["extracted_data"],
        action=result["action"]
    )

@app.get("/")
def root():
    return {"message": "AI-First CRM HCP Module API", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)