from fastapi import APIRouter, HTTPException, Depends, status
from typing import List, Optional

from app.models.relationship import (
    RelationshipCreate, RelationshipInvite, RelationshipResponse, 
    RelationshipStatus
)
from app.models.user import User
from app.services.relationship_service import relationship_service
from app.services.auth_service import auth_service
from app.routes.auth import get_current_user
from app.utils.websocket_manager import websocket_manager

router = APIRouter(prefix="/relationships", tags=["relationships"])


@router.post("/invite", response_model=dict)
async def send_relationship_invite(
    invite_data: RelationshipCreate,
    current_user: User = Depends(get_current_user)
):
    """Send a relationship invitation to another user"""
    try:
        # Check if user already has a relationship
        existing_relationship = relationship_service.get_user_relationship(current_user.id)
        if existing_relationship and existing_relationship.relationship_status in [RelationshipStatus.ACTIVE, RelationshipStatus.PENDING]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already have an active or pending relationship"
            )
        
        # Create the invitation
        invite = relationship_service.create_relationship_invite(
            current_user.id, invite_data.partner_email
        )
        
        # Notify the invited user via WebSocket if they're connected
        invited_user = auth_service.get_user_by_email(invite_data.partner_email)
        if invited_user and websocket_manager.is_user_connected(invited_user.id):
            notification = {
                "type": "relationship_invite",
                "data": {
                    "invite_id": invite.invite_id,
                    "from_user_name": current_user.name,
                    "from_user_email": current_user.email,
                    "created_at": invite.created_at.isoformat(),
                    "expires_at": invite.expires_at.isoformat()
                }
            }
            await websocket_manager.send_personal_message(notification, invited_user.id)
        
        return {
            "message": "Relationship invitation sent successfully",
            "invite_id": invite.invite_id,
            "partner_email": invite_data.partner_email,
            "expires_at": invite.expires_at.isoformat()
        }
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send invitation"
        )


@router.get("/me", response_model=Optional[RelationshipResponse])
async def get_my_relationship(current_user: User = Depends(get_current_user)):
    """Get current user's relationship status"""
    relationship_response = relationship_service.get_relationship_response(current_user.id)
    return relationship_response


@router.get("/partner", response_model=dict)
async def get_partner_profile(current_user: User = Depends(get_current_user)):
    """Get partner's profile information"""
    partner = relationship_service.get_partner_profile(current_user.id)
    if not partner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active relationship found"
        )
    
    return {
        "id": partner.id,
        "name": partner.name,
        "email": partner.email,
        "profile_picture_url": partner.profile_picture_url,
        "timezone": partner.timezone,
        "last_login": partner.last_login.isoformat() if partner.last_login else None
    }


@router.post("/accept/{invite_id}", response_model=dict)
async def accept_relationship_invite(
    invite_id: str,
    current_user: User = Depends(get_current_user)
):
    """Accept a relationship invitation"""
    try:
        # Accept the invitation
        relationship = relationship_service.accept_relationship_invite(invite_id, current_user.id)
        
        # Notify both users via WebSocket if they're connected
        partner_id = relationship_service.get_partner_id(current_user.id)
        if partner_id:
            # Notify current user
            if websocket_manager.is_user_connected(current_user.id):
                notification = {
                    "type": "relationship_accepted",
                    "data": {
                        "relationship_id": relationship.id,
                        "partner_name": relationship_service.get_partner_profile(current_user.id).name,
                        "started_at": relationship.started_at.isoformat()
                    }
                }
                await websocket_manager.send_personal_message(notification, current_user.id)
            
            # Notify partner
            if websocket_manager.is_user_connected(partner_id):
                notification = {
                    "type": "relationship_accepted",
                    "data": {
                        "relationship_id": relationship.id,
                        "partner_name": current_user.name,
                        "started_at": relationship.started_at.isoformat()
                    }
                }
                await websocket_manager.send_personal_message(notification, partner_id)
        
        return {
            "message": "Relationship invitation accepted successfully",
            "relationship_id": relationship.id,
            "partner_id": partner_id,
            "started_at": relationship.started_at.isoformat()
        }
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to accept invitation"
        )


@router.get("/invites", response_model=List[RelationshipInvite])
async def get_pending_invites(current_user: User = Depends(get_current_user)):
    """Get all pending relationship invitations for the current user"""
    invites = relationship_service.get_pending_invites_for_user(current_user.email)
    return invites


@router.post("/pause", response_model=dict)
async def pause_relationship(current_user: User = Depends(get_current_user)):
    """Pause the current relationship"""
    success = relationship_service.pause_relationship(current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active relationship found to pause"
        )
    
    # Notify partner via WebSocket if connected
    partner_id = relationship_service.get_partner_id(current_user.id)
    if partner_id and websocket_manager.is_user_connected(partner_id):
        notification = {
            "type": "relationship_paused",
            "data": {
                "paused_by": current_user.name,
                "paused_at": relationship_service.get_user_relationship(current_user.id).updated_at.isoformat()
            }
        }
        await websocket_manager.send_personal_message(notification, partner_id)
    
    return {"message": "Relationship paused successfully"}


@router.post("/end", response_model=dict)
async def end_relationship(current_user: User = Depends(get_current_user)):
    """End the current relationship"""
    success = relationship_service.end_relationship(current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active relationship found to end"
        )
    
    # Notify partner via WebSocket if connected
    partner_id = relationship_service.get_partner_id(current_user.id)
    if partner_id and websocket_manager.is_user_connected(partner_id):
        notification = {
            "type": "relationship_ended",
            "data": {
                "ended_by": current_user.name,
                "ended_at": relationship_service.get_user_relationship(current_user.id).ended_at.isoformat()
            }
        }
        await websocket_manager.send_personal_message(notification, partner_id)
    
    return {"message": "Relationship ended successfully"}


@router.get("/status", response_model=dict)
async def get_relationship_status(current_user: User = Depends(get_current_user)):
    """Get detailed relationship status"""
    relationship = relationship_service.get_user_relationship(current_user.id)
    partner = relationship_service.get_partner_profile(current_user.id)
    
    if not relationship:
        return {
            "has_relationship": False,
            "status": "single",
            "partner": None
        }
    
    return {
        "has_relationship": True,
        "status": relationship.relationship_status.value,
        "relationship_id": relationship.id,
        "created_at": relationship.created_at.isoformat(),
        "started_at": relationship.started_at.isoformat() if relationship.started_at else None,
        "partner": {
            "id": partner.id,
            "name": partner.name,
            "email": partner.email,
            "profile_picture_url": partner.profile_picture_url,
            "last_login": partner.last_login.isoformat() if partner.last_login else None
        } if partner else None
    }
