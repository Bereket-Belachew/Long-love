from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List, Optional
import json
import logging

from app.services.auth_service import auth_service
from app.services.relationship_service import relationship_service

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        # Dictionary to store active connections: {user_id: websocket}
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str) -> bool:
        """Accept a WebSocket connection and store it"""
        try:
            await websocket.accept()
            self.active_connections[user_id] = websocket
            logger.info(f"User {user_id} connected to WebSocket")
            return True
        except Exception as e:
            logger.error(f"Error connecting user {user_id}: {e}")
            return False
    
    def disconnect(self, user_id: str):
        """Remove a WebSocket connection"""
        if user_id in self.active_connections:
            del self.active_connections[user_id]
            logger.info(f"User {user_id} disconnected from WebSocket")
    
    async def send_personal_message(self, message: dict, user_id: str) -> bool:
        """Send a message to a specific user"""
        if user_id not in self.active_connections:
            logger.warning(f"User {user_id} is not connected")
            return False
        
        websocket = self.active_connections[user_id]
        try:
            await websocket.send_text(json.dumps(message))
            return True
        except Exception as e:
            logger.error(f"Error sending message to user {user_id}: {e}")
            # Remove the connection if it's broken
            self.disconnect(user_id)
            return False
    
    async def broadcast_to_relationship(self, message: dict, sender_id: str) -> bool:
        """Broadcast a message to both users in a relationship"""
        partner_id = relationship_service.get_partner_id(sender_id)
        if not partner_id:
            logger.warning(f"No partner found for user {sender_id}")
            return False
        
        # Send to partner
        success = await self.send_personal_message(message, partner_id)
        
        # Also send to sender (for confirmation)
        await self.send_personal_message(message, sender_id)
        
        return success
    
    async def broadcast_message_created(self, message_data: dict, sender_id: str):
        """Broadcast when a new message is created"""
        partner_id = relationship_service.get_partner_id(sender_id)
        if not partner_id:
            return False
        
        # Create the message payload
        message_payload = {
            "type": "new_message",
            "data": message_data
        }
        
        # Send to partner
        await self.send_personal_message(message_payload, partner_id)
        
        # Send confirmation to sender
        confirmation_payload = {
            "type": "message_sent",
            "data": message_data
        }
        await self.send_personal_message(confirmation_payload, sender_id)
        
        return True
    
    async def broadcast_ai_message(self, message_data: dict, user_id: str):
        """Broadcast an AI-generated message"""
        partner_id = relationship_service.get_partner_id(user_id)
        if not partner_id:
            return False
        
        message_payload = {
            "type": "ai_message",
            "data": message_data
        }
        
        # Send to both users
        await self.send_personal_message(message_payload, user_id)
        await self.send_personal_message(message_payload, partner_id)
        
        return True
    
    async def send_relationship_update(self, user_id: str, update_type: str, data: dict):
        """Send relationship status updates"""
        partner_id = relationship_service.get_partner_id(user_id)
        
        message_payload = {
            "type": "relationship_update",
            "update_type": update_type,
            "data": data
        }
        
        # Send to both users if they have a relationship
        await self.send_personal_message(message_payload, user_id)
        if partner_id:
            await self.send_personal_message(message_payload, partner_id)
    
    def get_connected_users(self) -> List[str]:
        """Get list of currently connected user IDs"""
        return list(self.active_connections.keys())
    
    def is_user_connected(self, user_id: str) -> bool:
        """Check if a user is currently connected"""
        return user_id in self.active_connections
    
    async def authenticate_websocket(self, websocket: WebSocket, token: str) -> Optional[str]:
        """Authenticate WebSocket connection using JWT token"""
        try:
            user = auth_service.get_current_user(token)
            if not user:
                await websocket.close(code=1008, reason="Invalid authentication token")
                return None
            return user.id
        except Exception as e:
            logger.error(f"WebSocket authentication error: {e}")
            await websocket.close(code=1008, reason="Authentication failed")
            return None


# Global instance
websocket_manager = ConnectionManager()
