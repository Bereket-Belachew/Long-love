"""
Message data models for the Long Love application.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum

class MessageType(str, Enum):
    TEXT = "text"
    AI_GENERATED = "ai_generated"
    SYSTEM = "system"

class MessageBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)
    sender_id: Optional[str] = Field(None, min_length=1)  # Optional, set by backend
    receiver_id: str = Field(..., min_length=1)
    message_type: MessageType = MessageType.TEXT

class MessageCreate(MessageBase):
    pass

class Message(MessageBase):
    id: str
    timestamp: datetime
    ai_generated: bool = False
    
    class Config:
        from_attributes = True

class AIMessageRequest(BaseModel):
    context: str = Field(..., description="Context for AI message generation")
    tone: str = Field("caring", description="Tone of the AI message")
    sender_id: Optional[str] = Field(None)  # Optional, set by backend
    receiver_id: str