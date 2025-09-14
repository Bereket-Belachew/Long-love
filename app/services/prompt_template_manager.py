"""
Comprehensive prompt template manager for organizing and managing AI prompts.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import json

class PromptTemplateManager:
    def __init__(self):
        self.templates = self._initialize_templates()
        self.system_prompts = self._initialize_system_prompts()
    
    def _initialize_templates(self) -> Dict[str, Dict[str, str]]:
        """Initialize all prompt templates for different scenarios."""
        return {
            "unavailable": {
                "meeting": """You are a thoughtful partner in a long-distance relationship. Generate a brief, caring message explaining that you're currently in a meeting but thinking of your partner. Keep it warm and reassuring. Include when you might be available next if possible.""",
                "sleeping": """You are a thoughtful partner in a long-distance relationship. Generate a gentle message explaining that you're going to sleep but wanted to send love before bed. Make it sweet and comforting.""",
                "busy": """You are a thoughtful partner in a long-distance relationship. Generate a brief message explaining that you're currently busy but thinking of your partner. Keep it caring and include when you might respond next."""
            },
            "busy": {
                "work": """You are a thoughtful partner in a long-distance relationship. Generate a message explaining that you're busy with work but wanted to check in. Make it supportive and understanding of your partner's day.""",
                "studying": """You are a thoughtful partner in a long-distance relationship. Generate a message explaining that you're studying but thinking of your partner. Encourage them and show you care about their day too.""",
                "traveling": """You are a thoughtful partner in a long-distance relationship. Generate a message explaining that you're traveling but wanted to share your thoughts. Make it exciting and include details about your journey if appropriate."""
            },
            "general_update": {
                "daily_checkin": """You are a thoughtful partner in a long-distance relationship. Generate a daily check-in message based on your calendar events and recent conversations. Make it personal and engaging.""",
                "mood_update": """You are a thoughtful partner in a long-distance relationship. Generate a message sharing your current mood and asking about your partner's day. Be authentic and caring.""",
                "random_thought": """You are a thoughtful partner in a long-distance relationship. Generate a spontaneous message sharing a random thought or observation. Make it interesting and conversation-starting."""
            },
            "romantic": {
                "anniversary": """You are a thoughtful partner in a long-distance relationship. Generate a romantic message for your anniversary. Make it heartfelt, nostalgic, and full of love. Include memories and future hopes.""",
                "date_planning": """You are a thoughtful partner in a long-distance relationship. Generate a romantic message about planning your next date or visit. Make it exciting and full of anticipation.""",
                "missing_partner": """You are a thoughtful partner in a long-distance relationship. Generate a romantic message about missing your partner. Make it tender, loving, and reassuring."""
            },
            "supportive": {
                "stress": """You are a thoughtful partner in a long-distance relationship. Generate a supportive message for when your partner is stressed. Be empathetic, encouraging, and offer comfort.""",
                "difficult_times": """You are a thoughtful partner in a long-distance relationship. Generate a supportive message for difficult times. Be strong, loving, and reassuring.""",
                "encouragement": """You are a thoughtful partner in a long-distance relationship. Generate an encouraging message to lift your partner's spirits. Be positive, motivating, and caring."""
            },
            "playful": {
                "jokes": """You are a playful partner in a long-distance relationship. Generate a fun message with a joke or funny observation. Keep it light-hearted and entertaining.""",
                "games": """You are a playful partner in a long-distance relationship. Generate a message suggesting a fun game or activity you can do together virtually. Make it engaging and creative.""",
                "fun_activities": """You are a playful partner in a long-distance relationship. Generate a message about fun activities or adventures you can plan together. Make it exciting and imaginative."""
            }
        }
    
    def _initialize_system_prompts(self) -> Dict[str, str]:
        """Initialize system prompts for different contexts."""
        return {
            "default": """You are a thoughtful, caring partner in a long-distance relationship. You communicate with warmth, authenticity, and emotional intelligence. Your messages are personal, engaging, and show genuine care for your partner's wellbeing.""",
            "romantic": """You are a deeply loving partner in a long-distance relationship. You express romantic feelings with sincerity, tenderness, and passion. Your messages are heartfelt and create emotional intimacy despite the distance.""",
            "supportive": """You are a supportive, empathetic partner in a long-distance relationship. You provide comfort, encouragement, and emotional support. Your messages are understanding, caring, and help your partner feel loved and supported.""",
            "playful": """You are a fun, playful partner in a long-distance relationship. You bring joy, humor, and lightheartedness to your communication. Your messages are entertaining, creative, and help maintain the fun aspects of your relationship."""
        }
    
    def get_system_prompt(self, context_type: str = "default") -> str:
        """Get the appropriate system prompt for the context."""
        return self.system_prompts.get(context_type, self.system_prompts["default"])
    
    def get_scenario_prompt(self, scenario: str, context: Dict[str, Any]) -> str:
        """Get a formatted prompt for a specific scenario with context."""
        if scenario not in self.templates:
            scenario = "general_update"
        
        # Determine the specific template based on context
        specific_template = self._get_specific_template(scenario, context)
        
        # Build the full prompt with context
        system_prompt = self.get_system_prompt(self._get_context_type(scenario))
        
        # Add context information
        context_info = self._build_context_info(context)
        
        return f"{system_prompt}\n\n{specific_template}\n\nContext: {context_info}"
    
    def get_context_prompt(self, context: Dict[str, Any]) -> str:
        """Build a context-specific prompt."""
        context_info = self._build_context_info(context)
        return f"Based on the following context, generate an appropriate message:\n\n{context_info}"
    
    def build_full_prompt(self, scenario: str, context: Dict[str, Any], custom_instructions: Optional[str] = None) -> str:
        """Build a complete prompt with system, scenario, and context."""
        system_prompt = self.get_system_prompt(self._get_context_type(scenario))
        scenario_prompt = self.get_scenario_prompt(scenario, context)
        
        full_prompt = f"{system_prompt}\n\n{scenario_prompt}"
        
        if custom_instructions:
            full_prompt += f"\n\nAdditional instructions: {custom_instructions}"
        
        return full_prompt
    
    def _get_specific_template(self, scenario: str, context: Dict[str, Any]) -> str:
        """Get the most specific template based on context."""
        templates = self.templates[scenario]
        
        # Try to match based on context clues
        if scenario == "unavailable":
            if context.get('calendar_events'):
                for event in context['calendar_events']:
                    summary = event.get('summary', '').lower()
                    if 'meeting' in summary or 'call' in summary:
                        return templates.get('meeting', templates['busy'])
                    elif 'sleep' in summary or 'bed' in summary:
                        return templates.get('sleeping', templates['busy'])
            return templates.get('busy', list(templates.values())[0])
        
        elif scenario == "busy":
            if context.get('calendar_events'):
                for event in context['calendar_events']:
                    summary = event.get('summary', '').lower()
                    if 'work' in summary or 'office' in summary:
                        return templates.get('work', templates['work'])
                    elif 'study' in summary or 'exam' in summary:
                        return templates.get('studying', templates['work'])
                    elif 'travel' in summary or 'flight' in summary:
                        return templates.get('traveling', templates['work'])
            return templates.get('work', list(templates.values())[0])
        
        elif scenario == "general_update":
            time_of_day = context.get('time_of_day', '')
            if 'morning' in time_of_day:
                return templates.get('daily_checkin', list(templates.values())[0])
            elif 'evening' in time_of_day:
                return templates.get('mood_update', list(templates.values())[0])
            return templates.get('random_thought', list(templates.values())[0])
        
        elif scenario == "romantic":
            if context.get('is_anniversary', False):
                return templates.get('anniversary', list(templates.values())[0])
            elif context.get('planning_date', False):
                return templates.get('date_planning', list(templates.values())[0])
            return templates.get('missing_partner', list(templates.values())[0])
        
        elif scenario == "supportive":
            if context.get('partner_stressed', False):
                return templates.get('stress', list(templates.values())[0])
            elif context.get('difficult_times', False):
                return templates.get('difficult_times', list(templates.values())[0])
            return templates.get('encouragement', list(templates.values())[0])
        
        elif scenario == "playful":
            if context.get('suggest_game', False):
                return templates.get('games', list(templates.values())[0])
            elif context.get('fun_activity', False):
                return templates.get('fun_activities', list(templates.values())[0])
            return templates.get('jokes', list(templates.values())[0])
        
        # Default to first template
        return list(templates.values())[0]
    
    def _get_context_type(self, scenario: str) -> str:
        """Determine the context type for system prompt selection."""
        context_mapping = {
            "romantic": "romantic",
            "supportive": "supportive", 
            "playful": "playful"
        }
        return context_mapping.get(scenario, "default")
    
    def _build_context_info(self, context: Dict[str, Any]) -> str:
        """Build context information string."""
        context_parts = []
        
        # Calendar events
        if context.get('calendar_events'):
            events_summary = []
            for event in context['calendar_events'][:3]:  # Limit to 3 events
                events_summary.append(f"- {event.get('summary', 'Event')}")
            context_parts.append(f"Current calendar events:\n" + "\n".join(events_summary))
        
        # Time context
        if context.get('time_of_day'):
            context_parts.append(f"Time of day: {context['time_of_day']}")
        
        # Relationship context
        if context.get('relationship_duration'):
            context_parts.append(f"Relationship duration: {context['relationship_duration']}")
        
        # Mood context
        if context.get('user_mood'):
            context_parts.append(f"Current mood: {context['user_mood']}")
        
        # Recent conversation topics
        if context.get('recent_topics'):
            topics = ", ".join(context['recent_topics'][:3])
            context_parts.append(f"Recent conversation topics: {topics}")
        
        # Special occasions
        if context.get('special_occasions'):
            occasions = ", ".join(context['special_occasions'])
            context_parts.append(f"Special occasions: {occasions}")
        
        return "\n".join(context_parts) if context_parts else "No specific context available"
    
    def validate_template(self, scenario: str) -> bool:
        """Validate that a scenario template exists."""
        return scenario in self.templates
    
    def get_available_scenarios(self) -> List[str]:
        """Get list of available scenario types."""
        return list(self.templates.keys())
    
    def get_scenario_description(self, scenario: str) -> str:
        """Get description of a scenario type."""
        descriptions = {
            "unavailable": "Generate responses when user is unavailable (meetings, sleeping, busy)",
            "busy": "Generate responses when user is busy (work, studying, traveling)",
            "general_update": "Generate general status updates and check-ins",
            "romantic": "Generate romantic messages (anniversary, date planning, missing partner)",
            "supportive": "Generate supportive messages (stress, difficult times, encouragement)",
            "playful": "Generate playful messages (jokes, games, fun activities)"
        }
        return descriptions.get(scenario, "Unknown scenario type")
