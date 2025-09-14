"""
AI context service to gather and process context information for message generation.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from app.services.calendar_service import calendar_service
from app.services.relationship_service import relationship_service
from app.models.ai_message import AIMessageContext

class AIContextService:
    def __init__(self):
        self.calendar_service = calendar_service
        self.relationship_service = relationship_service
        self._context_cache = {}
        self._cache_ttl = 300  # 5 minutes cache TTL
    
    def gather_user_context(self, user_id: str) -> Dict[str, Any]:
        """Gather comprehensive context information for a user."""
        context = {
            'user_id': user_id,
            'timestamp': datetime.now(),
            'calendar_events': self._get_calendar_context(user_id),
            'time_of_day': self._get_time_context(),
            'relationship_context': self._get_relationship_context(user_id),
            'recent_topics': self._get_recent_topics(user_id),
            'special_occasions': self._get_special_occasions(user_id),
            'user_mood': self._detect_user_mood(user_id),
            'partner_mood': self._detect_partner_mood(user_id)
        }
        
        # Cache the context
        self._context_cache[user_id] = {
            'context': context,
            'timestamp': datetime.now()
        }
        
        return context
    
    def analyze_calendar_events(self, user_id: str) -> Dict[str, Any]:
        """Analyze calendar events for AI context."""
        events = self.calendar_service.get_upcoming_events(days_ahead=1)
        
        analysis = {
            'current_events': [],
            'upcoming_events': [],
            'busy_periods': [],
            'free_time': [],
            'event_emotions': {}
        }
        
        now = datetime.now()
        
        for event in events:
            event_start = event.get('start', now)
            event_end = event.get('end', now + timedelta(hours=1))
            
            # Determine if event is current, upcoming, or past
            if event_start <= now <= event_end:
                analysis['current_events'].append(event)
            elif event_start > now:
                analysis['upcoming_events'].append(event)
            
            # Analyze event emotions
            summary = event.get('summary', '').lower()
            if any(word in summary for word in ['meeting', 'call', 'work']):
                analysis['event_emotions'][event.get('summary', '')] = 'busy'
            elif any(word in summary for word in ['date', 'anniversary', 'celebration']):
                analysis['event_emotions'][event.get('summary', '')] = 'happy'
            elif any(word in summary for word in ['exam', 'deadline', 'stress']):
                analysis['event_emotions'][event.get('summary', '')] = 'stressed'
        
        return analysis
    
    def get_relationship_context(self, user_id: str) -> Dict[str, Any]:
        """Get relationship context information."""
        try:
            # This would integrate with the relationship service
            # For now, return mock data
            return {
                'relationship_duration': '6 months',
                'relationship_status': 'active',
                'last_visit': '2 weeks ago',
                'next_visit': '3 weeks from now',
                'anniversary_date': 'March 15th',
                'important_dates': ['March 15th - Anniversary', 'June 10th - First meeting'],
                'relationship_health': 'strong',
                'communication_frequency': 'daily'
            }
        except Exception:
            return {
                'relationship_duration': 'unknown',
                'relationship_status': 'active',
                'relationship_health': 'unknown'
            }
    
    def build_message_context(self, user_id: str, scenario: str) -> AIMessageContext:
        """Build a complete message context for AI generation."""
        context_data = self.gather_user_context(user_id)
        
        return AIMessageContext(
            calendar_events=context_data.get('calendar_events', []),
            user_mood=context_data.get('user_mood'),
            relationship_status=context_data.get('relationship_context', {}).get('relationship_status'),
            time_of_day=context_data.get('time_of_day'),
            previous_messages=self._get_recent_messages(user_id),
            relationship_duration=context_data.get('relationship_context', {}).get('relationship_duration'),
            recent_topics=context_data.get('recent_topics', []),
            special_occasions=context_data.get('special_occasions', []),
            partner_mood=context_data.get('partner_mood'),
            is_anniversary=self._check_anniversary(context_data),
            planning_date=self._check_date_planning(context_data),
            partner_stressed=self._check_partner_stress(context_data),
            difficult_times=self._check_difficult_times(context_data),
            suggest_game=self._should_suggest_game(context_data),
            fun_activity=self._should_suggest_activity(context_data)
        )
    
    def detect_user_status(self, user_id: str) -> str:
        """Detect if user is available, busy, or unavailable."""
        calendar_analysis = self.analyze_calendar_events(user_id)
        
        if calendar_analysis['current_events']:
            current_event = calendar_analysis['current_events'][0]
            summary = current_event.get('summary', '').lower()
            
            if any(word in summary for word in ['meeting', 'call', 'interview']):
                return 'unavailable'
            elif any(word in summary for word in ['work', 'study', 'exam']):
                return 'busy'
            elif any(word in summary for word in ['sleep', 'nap', 'rest']):
                return 'unavailable'
        
        # Check if user has been inactive
        if self._is_user_inactive(user_id):
            return 'unavailable'
        
        return 'available'
    
    def get_conversation_history(self, user_id: str, partner_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent conversation history between users."""
        # This would integrate with the message service
        # For now, return mock data
        return [
            {
                'id': 'msg1',
                'content': 'Good morning! How are you today?',
                'sender_id': partner_id,
                'timestamp': datetime.now() - timedelta(hours=2),
                'ai_generated': False
            },
            {
                'id': 'msg2', 
                'content': 'I\'m doing well, thanks! Just getting ready for work.',
                'sender_id': user_id,
                'timestamp': datetime.now() - timedelta(hours=1),
                'ai_generated': False
            }
        ]
    
    def analyze_relationship_health(self, user_id: str) -> Dict[str, Any]:
        """Analyze the health of the relationship based on communication patterns."""
        # This would analyze message frequency, sentiment, etc.
        return {
            'communication_frequency': 'daily',
            'sentiment_trend': 'positive',
            'response_time': 'quick',
            'engagement_level': 'high',
            'concerns': [],
            'strengths': ['regular communication', 'positive sentiment', 'quick responses']
        }
    
    def suggest_conversation_topics(self, user_id: str) -> List[str]:
        """Suggest conversation topics based on context."""
        context = self.gather_user_context(user_id)
        topics = []
        
        # Suggest based on calendar events
        if context.get('calendar_events'):
            for event in context['calendar_events'][:2]:
                summary = event.get('summary', '')
                if 'work' in summary.lower():
                    topics.append('How was work today?')
                elif 'study' in summary.lower():
                    topics.append('How are your studies going?')
                elif 'travel' in summary.lower():
                    topics.append('Tell me about your trip!')
        
        # Suggest based on time of day
        time_of_day = context.get('time_of_day', '')
        if 'morning' in time_of_day:
            topics.extend(['Good morning! How did you sleep?', 'What are your plans for today?'])
        elif 'evening' in time_of_day:
            topics.extend(['How was your day?', 'What was the highlight of your day?'])
        
        # Suggest based on relationship context
        relationship_context = context.get('relationship_context', {})
        if relationship_context.get('next_visit'):
            topics.append(f'I\'m excited about our visit {relationship_context["next_visit"]}!')
        
        return topics[:5]  # Limit to 5 topics
    
    def _get_calendar_context(self, user_id: str) -> List[Dict[str, Any]]:
        """Get calendar context for the user."""
        try:
            return self.calendar_service.get_upcoming_events(days_ahead=1)
        except Exception:
            return []
    
    def _get_time_context(self) -> str:
        """Get time of day context."""
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return 'morning'
        elif 12 <= hour < 17:
            return 'afternoon'
        elif 17 <= hour < 21:
            return 'evening'
        else:
            return 'night'
    
    def _get_relationship_context(self, user_id: str) -> Dict[str, Any]:
        """Get relationship context for the user."""
        try:
            partner_id = self.relationship_service.get_partner_id(user_id)
            relationship_status = self.relationship_service.get_relationship_status(user_id)
            
            return {
                'has_partner': partner_id is not None,
                'partner_id': partner_id,
                'relationship_status': relationship_status,
                'relationship_duration': 'unknown',  # Would calculate from relationship start date
                'last_interaction': 'unknown'  # Would get from message history
            }
        except Exception:
            return {
                'has_partner': False,
                'partner_id': None,
                'relationship_status': 'single',
                'relationship_duration': 'unknown',
                'last_interaction': 'unknown'
            }
    
    def _get_recent_topics(self, user_id: str) -> List[str]:
        """Get recent conversation topics."""
        # This would analyze recent messages for topics
        # For now, return mock data
        return ['work', 'weekend plans', 'food', 'travel']
    
    def _get_special_occasions(self, user_id: str) -> List[str]:
        """Get upcoming special occasions."""
        # This would check for birthdays, anniversaries, etc.
        return ['Anniversary in 2 weeks', 'Partner\'s birthday next month']
    
    def _detect_user_mood(self, user_id: str) -> str:
        """Detect user's current mood based on recent activity."""
        # This would analyze recent messages, calendar events, etc.
        return 'content'
    
    def _detect_partner_mood(self, user_id: str) -> str:
        """Detect partner's current mood."""
        # This would analyze partner's recent messages
        return 'happy'
    
    def _get_recent_messages(self, user_id: str) -> List[Dict[str, Any]]:
        """Get recent messages for context."""
        # This would integrate with the message service
        return []
    
    def _check_anniversary(self, context_data: Dict[str, Any]) -> bool:
        """Check if it's an anniversary or special date."""
        # This would check against important dates
        return False
    
    def _check_date_planning(self, context_data: Dict[str, Any]) -> bool:
        """Check if user is planning a date."""
        # This would check calendar events or recent messages
        return False
    
    def _check_partner_stress(self, context_data: Dict[str, Any]) -> bool:
        """Check if partner is stressed."""
        # This would analyze partner's recent messages
        return False
    
    def _check_difficult_times(self, context_data: Dict[str, Any]) -> bool:
        """Check if going through difficult times."""
        # This would analyze relationship health and recent events
        return False
    
    def _should_suggest_game(self, context_data: Dict[str, Any]) -> bool:
        """Determine if should suggest a game."""
        # This would check if it's appropriate time for games
        time_of_day = context_data.get('time_of_day', '')
        return time_of_day in ['evening', 'night']
    
    def _should_suggest_activity(self, context_data: Dict[str, Any]) -> bool:
        """Determine if should suggest fun activity."""
        # This would check context for appropriate timing
        return True
    
    def _is_user_inactive(self, user_id: str) -> bool:
        """Check if user has been inactive."""
        # This would check last activity timestamp
        return False
