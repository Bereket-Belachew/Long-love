from datetime import datetime, timedelta
from typing import Optional, List, Dict
import uuid

from app.models.relationship import (
    Relationship, RelationshipCreate, RelationshipInvite, 
    RelationshipStatus, RelationshipResponse
)
from app.models.user import User
from app.services.auth_service import auth_service


class RelationshipService:
    def __init__(self):
        self.relationships: List[Relationship] = []  # In-memory storage
        self.invites: List[RelationshipInvite] = []  # In-memory storage
    
    def create_relationship_invite(self, from_user_id: str, partner_email: str) -> RelationshipInvite:
        """Create a relationship invitation"""
        # Check if partner exists
        partner = auth_service.get_user_by_email(partner_email)
        if not partner:
            raise ValueError("User with this email does not exist")
        
        # Check if user is trying to invite themselves
        if partner.id == from_user_id:
            raise ValueError("Cannot create relationship with yourself")
        
        # Check if relationship already exists
        existing_relationship = self.get_user_relationship(from_user_id)
        if existing_relationship and existing_relationship.relationship_status in [RelationshipStatus.ACTIVE, RelationshipStatus.PENDING]:
            raise ValueError("User already has an active or pending relationship")
        
        # Check if partner already has a relationship
        partner_relationship = self.get_user_relationship(partner.id)
        if partner_relationship and partner_relationship.relationship_status in [RelationshipStatus.ACTIVE, RelationshipStatus.PENDING]:
            raise ValueError("Partner already has an active or pending relationship")
        
        # Create invite
        invite_id = str(uuid.uuid4())
        invite = RelationshipInvite(
            invite_id=invite_id,
            from_user_id=from_user_id,
            to_user_email=partner_email,
            created_at=datetime.utcnow(),
            expires_at=datetime.utcnow() + timedelta(days=7),  # Expires in 7 days
            status=RelationshipStatus.PENDING
        )
        
        self.invites.append(invite)
        return invite
    
    def accept_relationship_invite(self, invite_id: str, accepting_user_id: str) -> Relationship:
        """Accept a relationship invitation"""
        # Find the invite
        invite = None
        for inv in self.invites:
            if inv.invite_id == invite_id:
                invite = inv
                break
        
        if not invite:
            raise ValueError("Invitation not found")
        
        # Check if invite is still valid
        if invite.expires_at < datetime.utcnow():
            raise ValueError("Invitation has expired")
        
        if invite.status != RelationshipStatus.PENDING:
            raise ValueError("Invitation is no longer pending")
        
        # Verify the accepting user is the intended recipient
        accepting_user = auth_service.get_user_by_id(accepting_user_id)
        if not accepting_user or accepting_user.email != invite.to_user_email:
            raise ValueError("You are not authorized to accept this invitation")
        
        # Create the relationship
        relationship_id = str(uuid.uuid4())
        relationship = Relationship(
            id=relationship_id,
            user1_id=invite.from_user_id,
            user2_id=accepting_user_id,
            relationship_status=RelationshipStatus.ACTIVE,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            started_at=datetime.utcnow(),
            invite_id=invite_id
        )
        
        self.relationships.append(relationship)
        
        # Mark invite as accepted
        invite.status = RelationshipStatus.ACTIVE
        
        return relationship
    
    def get_user_relationship(self, user_id: str) -> Optional[Relationship]:
        """Get the active relationship for a user"""
        for relationship in self.relationships:
            if (relationship.user1_id == user_id or relationship.user2_id == user_id) and \
               relationship.relationship_status == RelationshipStatus.ACTIVE:
                return relationship
        return None
    
    def get_partner_id(self, user_id: str) -> Optional[str]:
        """Get the partner's user ID for a given user"""
        relationship = self.get_user_relationship(user_id)
        if not relationship:
            return None
        
        if relationship.user1_id == user_id:
            return relationship.user2_id
        else:
            return relationship.user1_id
    
    def get_partner_profile(self, user_id: str) -> Optional[User]:
        """Get the partner's profile information"""
        partner_id = self.get_partner_id(user_id)
        if not partner_id:
            return None
        
        return auth_service.get_user_by_id(partner_id)
    
    def validate_relationship_access(self, user_id: str, partner_id: str) -> bool:
        """Validate that two users are in an active relationship"""
        relationship = self.get_user_relationship(user_id)
        if not relationship:
            return False
        
        return (relationship.user1_id == partner_id or relationship.user2_id == partner_id) and \
               relationship.relationship_status == RelationshipStatus.ACTIVE
    
    def get_relationship_response(self, user_id: str) -> Optional[RelationshipResponse]:
        """Get relationship information formatted for API response"""
        relationship = self.get_user_relationship(user_id)
        if not relationship:
            return None
        
        partner_id = self.get_partner_id(user_id)
        partner = auth_service.get_user_by_id(partner_id)
        
        if not partner:
            return None
        
        return RelationshipResponse(
            id=relationship.id,
            partner_id=partner.id,
            partner_name=partner.name,
            partner_email=partner.email,
            relationship_status=relationship.relationship_status,
            created_at=relationship.created_at,
            started_at=relationship.started_at,
            partner_profile_picture_url=partner.profile_picture_url
        )
    
    def get_pending_invites_for_user(self, user_email: str) -> List[RelationshipInvite]:
        """Get all pending invites for a user"""
        pending_invites = []
        for invite in self.invites:
            if invite.to_user_email == user_email and invite.status == RelationshipStatus.PENDING:
                pending_invites.append(invite)
        return pending_invites
    
    def pause_relationship(self, user_id: str) -> bool:
        """Pause a relationship"""
        relationship = self.get_user_relationship(user_id)
        if not relationship:
            return False
        
        relationship.relationship_status = RelationshipStatus.PAUSED
        relationship.updated_at = datetime.utcnow()
        return True
    
    def end_relationship(self, user_id: str) -> bool:
        """End a relationship"""
        relationship = self.get_user_relationship(user_id)
        if not relationship:
            return False
        
        relationship.relationship_status = RelationshipStatus.ENDED
        relationship.updated_at = datetime.utcnow()
        relationship.ended_at = datetime.utcnow()
        return True


# Global instance
relationship_service = RelationshipService()
