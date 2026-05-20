from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

print(f"✅ Connecting to MySQL database...")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Interaction(Base):
    __tablename__ = "interactions"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    hcp_name = Column(String(255), nullable=False)
    hcp_specialty = Column(String(255), nullable=True)
    hcp_hospital = Column(String(255), nullable=True)
    interaction_type = Column(String(50), default="meeting")
    interaction_date = Column(DateTime, default=datetime.now)
    summary = Column(Text, nullable=True)
    key_insights = Column(Text, nullable=True)
    next_steps = Column(Text, nullable=True)
    sentiment = Column(String(50), nullable=True)
    products_discussed = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

# Create tables automatically
Base.metadata.create_all(bind=engine)
print("✅ Database tables ready!")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()