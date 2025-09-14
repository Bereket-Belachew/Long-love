"""
Message service for handling message storage and retrieval.
"""

from typing import List
from app.models.message import Message, MessageType
import datetime
import uuid

class MessageService:
    def __init__(self):
        self.messages = []
    
    def create_message(self, message_data: dict) -> Message:
        message = Message(
            id=str(uuid.uuid4()),
            content=message_data["content"],
            sender_id=message_data["sender_id"],
            receiver_id=message_data["receiver_id"],
            message_type=message_data.get("message_type", MessageType.TEXT),
            timestamp=datetime.datetime.now(),
            ai_generated=message_data.get("ai_generated", False)
        )
        self.messages.append(message)
        return message
    
    def get_messages_between_users(self, user1_id: str, user2_id: str) -> List[Message]:
        return [msg for msg in self.messages 
                if (msg.sender_id == user1_id and msg.receiver_id == user2_id) or
                   (msg.sender_id == user2_id and msg.receiver_id == user1_id)]
    
    def get_recent_messages(self, user_id: str, limit: int = 10) -> List[Message]:
        user_messages = [msg for msg in self.messages 
                        if msg.sender_id == user_id or msg.receiver_id == user_id]
        return sorted(user_messages, key=lambda x: x.timestamp, reverse=True)[:limit]

# Global message service instance
message_service = MessageService()