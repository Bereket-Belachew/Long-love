from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, HTTPException, status
from typing import Optional
import json
import logging

from app.utils.websocket_manager import websocket_manager
from app.services.auth_service import auth_service
from app.services.relationship_service import relationship_service

router = APIRouter(tags=["websocket"])
logger = logging.getLogger(__name__)


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: str,
    token: Optional[str] = Query(None)
):
    """WebSocket endpoint for real-time messaging"""
    
    # Authenticate the user
    if not token:
        await websocket.close(code=1008, reason="No authentication token provided")
        return
    
    authenticated_user_id = await websocket_manager.authenticate_websocket(websocket, token)
    if not authenticated_user_id:
        return
    
    # Verify the user_id matches the authenticated user
    if authenticated_user_id != user_id:
        await websocket.close(code=1008, reason="User ID mismatch")
        return
    
    # Connect the user
    success = await websocket_manager.connect(websocket, user_id)
    if not success:
        return
    
    try:
        # Send welcome message
        welcome_message = {
            "type": "connection_established",
            "data": {
                "user_id": user_id,
                "message": "Connected to Long Love chat"
            }
        }
        await websocket.send_text(json.dumps(welcome_message))
        
        # Check if user has a relationship and notify partner
        relationship = relationship_service.get_user_relationship(user_id)
        if relationship:
            partner_id = relationship_service.get_partner_id(user_id)
            if partner_id and websocket_manager.is_user_connected(partner_id):
                # Notify partner that user came online
                online_notification = {
                    "type": "partner_online",
                    "data": {
                        "user_id": user_id,
                        "user_name": auth_service.get_user_by_id(user_id).name
                    }
                }
                await websocket_manager.send_personal_message(online_notification, partner_id)
        
        # Keep connection alive and handle incoming messages
        while True:
            try:
                # Wait for messages from the client
                data = await websocket.receive_text()
                message_data = json.loads(data)
                
                # Handle different message types
                await handle_websocket_message(user_id, message_data)
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                error_message = {
                    "type": "error",
                    "data": {
                        "message": "Invalid JSON format"
                    }
                }
                await websocket.send_text(json.dumps(error_message))
            except Exception as e:
                logger.error(f"Error handling WebSocket message: {e}")
                error_message = {
                    "type": "error",
                    "data": {
                        "message": "Internal server error"
                    }
                }
                await websocket.send_text(json.dumps(error_message))
    
    except WebSocketDisconnect:
        logger.info(f"User {user_id} disconnected")
    except Exception as e:
        logger.error(f"WebSocket error for user {user_id}: {e}")
    finally:
        # Clean up connection
        websocket_manager.disconnect(user_id)
        
        # Notify partner that user went offline
        relationship = relationship_service.get_user_relationship(user_id)
        if relationship:
            partner_id = relationship_service.get_partner_id(user_id)
            if partner_id and websocket_manager.is_user_connected(partner_id):
                offline_notification = {
                    "type": "partner_offline",
                    "data": {
                        "user_id": user_id,
                        "user_name": auth_service.get_user_by_id(user_id).name
                    }
                }
                await websocket_manager.send_personal_message(offline_notification, partner_id)


async def handle_websocket_message(user_id: str, message_data: dict):
    """Handle incoming WebSocket messages"""
    message_type = message_data.get("type")
    
    if message_type == "ping":
        # Handle ping/pong for connection keepalive
        pong_message = {
            "type": "pong",
            "data": {
                "timestamp": message_data.get("data", {}).get("timestamp")
            }
        }
        await websocket_manager.send_personal_message(pong_message, user_id)
    
    elif message_type == "typing":
        # Handle typing indicators
        partner_id = relationship_service.get_partner_id(user_id)
        if partner_id and websocket_manager.is_user_connected(partner_id):
            typing_message = {
                "type": "typing",
                "data": {
                    "user_id": user_id,
                    "user_name": auth_service.get_user_by_id(user_id).name,
                    "is_typing": message_data.get("data", {}).get("is_typing", True)
                }
            }
            await websocket_manager.send_personal_message(typing_message, partner_id)
    
    elif message_type == "message_read":
        # Handle message read receipts
        partner_id = relationship_service.get_partner_id(user_id)
        if partner_id and websocket_manager.is_user_connected(partner_id):
            read_message = {
                "type": "message_read",
                "data": {
                    "user_id": user_id,
                    "message_id": message_data.get("data", {}).get("message_id"),
                    "read_at": message_data.get("data", {}).get("read_at")
                }
            }
            await websocket_manager.send_personal_message(read_message, partner_id)
    
    else:
        # Unknown message type
        error_message = {
            "type": "error",
            "data": {
                "message": f"Unknown message type: {message_type}"
            }
        }
        await websocket_manager.send_personal_message(error_message, user_id)


@router.get("/ws/status")
async def get_websocket_status():
    """Get current WebSocket connection status"""
    connected_users = websocket_manager.get_connected_users()
    return {
        "connected_users": connected_users,
        "total_connections": len(connected_users)
    }


@router.get("/ws/users/{user_id}/status")
async def get_user_connection_status(user_id: str):
    """Check if a specific user is connected via WebSocket"""
    is_connected = websocket_manager.is_user_connected(user_id)
    return {
        "user_id": user_id,
        "is_connected": is_connected
    }
