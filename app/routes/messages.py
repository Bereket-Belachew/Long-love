"""
Message routes for the Long Love application.
"""

from fastapi import APIRouter, HTTPException, Depends, status
from typing import List, Optional

from app.models.message import Message, MessageCreate, AIMessageRequest
from app.models.user import User
from app.services.message_service import message_service
from app.services.openai_service import openai_service
from app.services.free_ai_service import free_ai_service
from app.services.relationship_service import relationship_service
from app.routes.auth import get_current_user
from app.utils.websocket_manager import websocket_manager

router = APIRouter(prefix="/messages", tags=["messages"])


@router.post("", response_model=Message)
async def create_message(
    message: MessageCreate,
    current_user: User = Depends(get_current_user)
):
    """Create a new message between users."""
    try:
        # Set sender_id from authenticated user
        message_data = message.dict()
        message_data["sender_id"] = current_user.id
        
        # Debug logging
        print(f"DEBUG: Creating message from {current_user.id} to {message.receiver_id}")
        print(f"DEBUG: Message data: {message_data}")
        
        # Validate that receiver is the user's partner
        if not relationship_service.validate_relationship_access(current_user.id, message.receiver_id):
            print(f"DEBUG: Relationship validation failed for {current_user.id} -> {message.receiver_id}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only send messages to your partner"
            )
        
        print(f"DEBUG: Relationship validation passed")
        
        # Create the message
        created_message = message_service.create_message(message_data)
        print(f"DEBUG: Message created successfully: {created_message.id}")
        
        # Broadcast via WebSocket
        await websocket_manager.broadcast_message_created(
            {
                "id": created_message.id,
                "content": created_message.content,
                "sender_id": created_message.sender_id,
                "receiver_id": created_message.receiver_id,
                "message_type": created_message.message_type,
                "created_at": created_message.timestamp.isoformat(),
                "timestamp": created_message.timestamp.isoformat(),  # Also include timestamp for compatibility
                "sender_name": current_user.name,
                "ai_generated": created_message.ai_generated
            },
            current_user.id
        )
        
        print(f"DEBUG: WebSocket broadcast completed")
        return created_message
    except HTTPException:
        raise
    except Exception as e:
        print(f"DEBUG: Exception in create_message: {str(e)}")
        print(f"DEBUG: Exception type: {type(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create message: {str(e)}")


@router.get("/conversation", response_model=List[Message])
async def get_conversation_messages(
    current_user: User = Depends(get_current_user)
):
    """Get all messages in the current user's relationship."""
    try:
        # Get partner ID
        partner_id = relationship_service.get_partner_id(current_user.id)
        if not partner_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No active relationship found"
            )
        
        # Get messages between current user and partner
        messages = message_service.get_messages_between_users(current_user.id, partner_id)
        return messages
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve messages: {str(e)}")


@router.get("/{user1_id}/{user2_id}", response_model=List[Message])
async def get_messages(
    user1_id: str, 
    user2_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get all messages between two users (admin/partner access only)."""
    try:
        # Validate that current user is one of the users in the conversation
        if current_user.id not in [user1_id, user2_id]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access your own conversations"
            )
        
        # Validate relationship access
        if not relationship_service.validate_relationship_access(user1_id, user2_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Users must be in an active relationship to access messages"
            )
        
        messages = message_service.get_messages_between_users(user1_id, user2_id)
        return messages
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve messages: {str(e)}")


@router.post("/ai/generate", response_model=Message)
async def generate_ai_message(
    request: AIMessageRequest,
    current_user: User = Depends(get_current_user)
):
    """Generate an AI-powered message."""
    try:
        # Validate that receiver is the user's partner
        if not relationship_service.validate_relationship_access(current_user.id, request.receiver_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only send AI messages to your partner"
            )
        
        # Generate AI message using free service
        ai_content = free_ai_service.generate_message(
            context=request.context,
            tone=request.tone
        )
        
        # Create and store the message
        message_data = {
            "content": ai_content,
            "sender_id": current_user.id,
            "receiver_id": request.receiver_id,
            "message_type": "ai_generated",
            "ai_generated": True
        }
        
        created_message = message_service.create_message(message_data)
        
        # Broadcast AI message via WebSocket
        await websocket_manager.broadcast_ai_message(
            {
                "id": created_message.id,
                "content": created_message.content,
                "sender_id": created_message.sender_id,
                "receiver_id": created_message.receiver_id,
                "message_type": created_message.message_type,
                "created_at": created_message.timestamp.isoformat(),
                "timestamp": created_message.timestamp.isoformat(),
                "sender_name": current_user.name,
                "ai_generated": True
            },
            current_user.id
        )
        
        return created_message
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate AI message: {str(e)}")


@router.get("/ai/templates", response_model=dict)
async def get_ai_templates():
    """Get available AI message templates."""
    try:
        templates = free_ai_service.get_available_templates()
        return {"templates": templates}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get AI templates: {str(e)}")


@router.post("/ai/status-update", response_model=Message)
async def generate_status_update(
    current_user: User = Depends(get_current_user)
):
    """Generate an AI-powered status update message."""
    try:
        # Get partner ID
        partner_id = relationship_service.get_partner_id(current_user.id)
        if not partner_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No active relationship found"
            )
        
        # Generate status update using free AI service
        ai_content = free_ai_service.generate_status_update(
            sender_name=current_user.name
        )
        
        # Create and store the message
        message_data = {
            "content": ai_content,
            "sender_id": current_user.id,
            "receiver_id": partner_id,
            "message_type": "ai_status_update",
            "ai_generated": True
        }
        
        created_message = message_service.create_message(message_data)
        
        # Broadcast AI status update via WebSocket
        await websocket_manager.broadcast_ai_message(
            {
                "id": created_message.id,
                "content": created_message.content,
                "sender_id": created_message.sender_id,
                "receiver_id": created_message.receiver_id,
                "message_type": created_message.message_type,
                "created_at": created_message.timestamp.isoformat(),
                "timestamp": created_message.timestamp.isoformat(),
                "sender_name": current_user.name,
                "ai_generated": True
            },
            current_user.id
        )
        
        return created_message
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate status update: {str(e)}")
