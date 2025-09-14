"""
Enhanced OpenAI service for AI-powered message generation with sophisticated prompt templates.
"""

import os
import openai
from typing import Dict, List, Optional, Any
from datetime import datetime
from app.config import settings
from app.services.prompt_template_manager import PromptTemplateManager
from app.services.ai_context_service import AIContextService

class OpenAIService:
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.prompt_manager = PromptTemplateManager()
        self.context_service = AIContextService()
        self.model = getattr(settings, 'ai_model_preference', 'gpt-3.5-turbo')
        self.default_temperature = getattr(settings, 'ai_temperature_default', 0.7)
        self.default_max_tokens = getattr(settings, 'ai_max_tokens_default', 200)
    
    def generate_message(self, context: str, tone: str = "caring") -> str:
        """Legacy method for backward compatibility."""
        try:
            if not settings.openai_api_key or settings.openai_api_key == "sk-test-key-for-development":
                return "I'm thinking of you! How was your day? (OpenAI API key not configured)"
                
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": f"You are a thoughtful partner in a long-distance relationship. Generate a {tone} message based on the context provided."
                    },
                    {
                        "role": "user", 
                        "content": f"Context: {context}\nGenerate a short, heartfelt message:"
                    }
                ],
                max_tokens=self.default_max_tokens,
                temperature=self.default_temperature
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"I'm thinking of you! How was your day? (AI service temporarily unavailable: {str(e)})"
    
    def generate_contextual_message(self, prompt: str, context: Dict[str, Any]) -> str:
        """Generate a message using a sophisticated prompt with context."""
        try:
            if not settings.openai_api_key or settings.openai_api_key == "sk-test-key-for-development":
                return "I'm thinking of you! How was your day? (OpenAI API key not configured)"
            
            # Build conversation history for context
            conversation_history = []
            if context.get('previous_messages'):
                for msg in context['previous_messages'][-3:]:  # Last 3 messages
                    role = "assistant" if msg.get('ai_generated') else "user"
                    conversation_history.append({
                        "role": role,
                        "content": msg.get('content', '')
                    })
            
            messages = [{"role": "system", "content": prompt}]
            messages.extend(conversation_history)
            messages.append({"role": "user", "content": "Generate a message based on the context provided."})
                
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.default_max_tokens,
                temperature=self.default_temperature
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"I'm thinking of you! How was your day? (AI service temporarily unavailable: {str(e)})"
    
    def generate_unavailable_response(self, context: Dict[str, Any]) -> str:
        """Generate an automated response when user is unavailable."""
        try:
            if not settings.openai_api_key or settings.openai_api_key == "sk-test-key-for-development":
                return "I'm currently unavailable but thinking of you! I'll get back to you soon."
            
            prompt = self.prompt_manager.get_scenario_prompt("unavailable", context)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": "Generate an appropriate unavailable response."}
                ],
                max_tokens=150,
                temperature=0.6  # Lower temperature for more consistent responses
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return "I'm currently unavailable but thinking of you! I'll get back to you soon."
    
    def generate_busy_response(self, context: Dict[str, Any]) -> str:
        """Generate a response when user is busy."""
        try:
            if not settings.openai_api_key or settings.openai_api_key == "sk-test-key-for-development":
                return "I'm having a busy day but thinking of you! I'll respond when I can."
            
            prompt = self.prompt_manager.get_scenario_prompt("busy", context)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": "Generate an appropriate busy response."}
                ],
                max_tokens=150,
                temperature=0.6
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return "I'm having a busy day but thinking of you! I'll respond when I can."
    
    def generate_status_update_with_calendar(self, user_id: str, events: List[Dict], previous_messages: List[Dict]) -> str:
        """Generate a status update considering calendar events and message history."""
        try:
            if not settings.openai_api_key or settings.openai_api_key == "sk-test-key-for-development":
                return "I'm having a busy day but thinking of you! How's your day going?"
            
            # Gather context
            context = self.context_service.gather_user_context(user_id)
            context['calendar_events'] = events
            context['previous_messages'] = previous_messages
            
            prompt = self.prompt_manager.get_scenario_prompt("general_update", context)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": "Generate a status update based on my calendar and recent conversations."}
                ],
                max_tokens=self.default_max_tokens,
                temperature=self.default_temperature
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return "I'm having a busy day but thinking of you! How's your day going?"
    
    def generate_status_update(self, events: list, previous_messages: list) -> str:
        """Legacy method for backward compatibility."""
        event_summary = ", ".join([event.get("summary", "event") for event in events]) if events else "no specific events"
        
        try:
            if not settings.openai_api_key or settings.openai_api_key == "sk-test-key-for-development":
                return "I'm having a busy day but thinking of you! How's your day going?"
                
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a thoughtful partner in a long-distance relationship. Generate a status update based on the user's calendar events and message history."
                    },
                    {
                        "role": "user", 
                        "content": f"Today's events: {event_summary}. Recent conversation context: {str(previous_messages[-3:]) if previous_messages else 'No recent messages'}. Generate a brief status update:"
                    }
                ],
                max_tokens=self.default_max_tokens,
                temperature=self.default_temperature
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return "I'm having a busy day but thinking of you! How's your day going?"

# Global OpenAI service instance - lazy initialization
_openai_service_instance = None

def get_openai_service():
    """Get the OpenAI service instance with lazy initialization."""
    global _openai_service_instance
    if _openai_service_instance is None:
        _openai_service_instance = OpenAIService()
    return _openai_service_instance

# Create a simple lazy loader class
class LazyOpenAIService:
    def __getattr__(self, name):
        return getattr(get_openai_service(), name)

# For backward compatibility
openai_service = LazyOpenAIService()