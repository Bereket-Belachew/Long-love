from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime
from enum import Enum


class RelationshipStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    PAUSED = "paused"
    ENDED = "ended"


class RelationshipBase(BaseModel):
    user1_id: str
    user2_id: str
    relationship_status: RelationshipStatus = RelationshipStatus.PENDING


class RelationshipCreate(BaseModel):
    partner_email: str
    
    @validator('partner_email')
    def validate_partner_email(cls, v):
        if not v or not v.strip():
            raise ValueError('Partner email is required')
        return v.strip().lower()


class RelationshipInvite(BaseModel):
    invite_id: str
    from_user_id: str
    to_user_email: str
    created_at: datetime
    expires_at: datetime
    status: RelationshipStatus = RelationshipStatus.PENDING


class Relationship(RelationshipBase):
    id: str
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    invite_id: Optional[str] = None
    
    @validator('user1_id', 'user2_id')
    def validate_users_not_same(cls, v, values):
        if 'user1_id' in values and 'user2_id' in values:
            if values['user1_id'] == values['user2_id']:
                raise ValueError('Users cannot create a relationship with themselves')
        return v
    
    class Config:
        from_attributes = True


class RelationshipResponse(BaseModel):
    id: str
    partner_id: str
    partner_name: str
    partner_email: str
    relationship_status: RelationshipStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    partner_profile_picture_url: Optional[str] = None
