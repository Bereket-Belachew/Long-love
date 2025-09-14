"""
Enhanced calendar service for Google Calendar integration with AI context support.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json
import os
from app.config import settings

class CalendarService:
    def __init__(self):
        self.credentials_path = settings.google_calendar_credentials_path
        self.service = None
        self._initialize_service()
    
    def _initialize_service(self):
        """Initialize Google Calendar service."""
        try:
            if not os.path.exists(self.credentials_path):
                print(f"Calendar credentials not found at {self.credentials_path}")
                return
            
            # In a real implementation, you would initialize the Google Calendar API here
            # For now, we'll just set up a placeholder
            self.service = "placeholder"
            print("Calendar service initialized (placeholder)")
            
        except Exception as e:
            print(f"Failed to initialize calendar service: {e}")
            self.service = None
    
    def get_upcoming_events(self, days_ahead: int = 7) -> List[Dict[str, Any]]:
        """Get upcoming events from the calendar."""
        if not self.service:
            return self._get_mock_events(days_ahead)
        
        # Placeholder implementation
        return self._get_mock_events(days_ahead)
    
    def get_current_availability(self, user_id: str) -> Dict[str, Any]:
        """Get current availability status for AI context."""
        now = datetime.now()
        events = self.get_upcoming_events(days_ahead=1)
        
        current_events = []
        upcoming_events = []
        
        for event in events:
            event_start = event.get('start', now)
            event_end = event.get('end', now + timedelta(hours=1))
            
            if event_start <= now <= event_end:
                current_events.append(event)
            elif event_start > now:
                upcoming_events.append(event)
        
        availability = {
            'is_available': len(current_events) == 0,
            'current_events': current_events,
            'upcoming_events': upcoming_events[:3],  # Next 3 events
            'next_free_time': self._get_next_free_time(events),
            'busy_periods': self._detect_busy_periods(events),
            'availability_status': self._determine_availability_status(current_events)
        }
        
        return availability
    
    def get_upcoming_events_summary(self, days_ahead: int = 3) -> str:
        """Get a summary of upcoming events for AI context."""
        events = self.get_upcoming_events(days_ahead)
        
        if not events:
            return "No upcoming events"
        
        summary_parts = []
        for event in events[:5]:  # Limit to 5 events
            start_time = event.get('start', datetime.now())
            summary = event.get('summary', 'Event')
            summary_parts.append(f"- {summary} at {start_time.strftime('%H:%M')}")
        
        return "Upcoming events:\n" + "\n".join(summary_parts)
    
    def detect_busy_periods(self, events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect busy periods from calendar events."""
        busy_periods = []
        
        for event in events:
            summary = event.get('summary', '').lower()
            if any(word in summary for word in ['meeting', 'work', 'call', 'interview', 'exam']):
                busy_periods.append({
                    'start': event.get('start'),
                    'end': event.get('end'),
                    'type': 'work_related',
                    'summary': event.get('summary'),
                    'stress_level': self._get_event_stress_level(event)
                })
        
        return busy_periods
    
    def get_event_context_for_ai(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Get AI-relevant context for a calendar event."""
        summary = event.get('summary', '')
        description = event.get('description', '')
        
        context = {
            'event_type': self._categorize_event(summary),
            'stress_level': self._get_event_stress_level(event),
            'emotion': self._get_event_emotion(event),
            'duration': self._get_event_duration(event),
            'is_important': self._is_important_event(event),
            'suggested_message_timing': self._suggest_message_timing(event),
            'keywords': self._extract_keywords(summary + ' ' + description)
        }
        
        return context
    
    def is_user_available(self, user_id: str) -> bool:
        """Check if user is currently available."""
        availability = self.get_current_availability(user_id)
        return availability['is_available']
    
    def get_next_free_time(self, events: List[Dict[str, Any]]) -> Optional[datetime]:
        """Get the next time when user will be free."""
        now = datetime.now()
        current_events = [e for e in events if e.get('start', now) <= now <= e.get('end', now)]
        
        if not current_events:
            return now
        
        # Find the end time of the current event
        current_event = current_events[0]
        return current_event.get('end', now + timedelta(hours=1))
    
    def suggest_message_timing(self, user_id: str) -> Dict[str, Any]:
        """Suggest optimal timing for sending messages."""
        events = self.get_upcoming_events(days_ahead=1)
        now = datetime.now()
        
        suggestions = {
            'immediate': True,
            'next_hour': True,
            'evening': True,
            'tomorrow_morning': True,
            'reasoning': []
        }
        
        # Check current availability
        if not self.is_user_available(user_id):
            suggestions['immediate'] = False
            suggestions['reasoning'].append("User is currently busy")
        
        # Check for evening events
        evening_events = [e for e in events if e.get('start', now).hour >= 18]
        if evening_events:
            suggestions['evening'] = False
            suggestions['reasoning'].append("User has evening events")
        
        # Check for morning events
        morning_events = [e for e in events if e.get('start', now).hour <= 10]
        if morning_events:
            suggestions['tomorrow_morning'] = False
            suggestions['reasoning'].append("User has morning events")
        
        return suggestions
    
    def create_event(self, event_data: Dict[str, Any]) -> bool:
        """Create a new calendar event."""
        if not self.service:
            return False
        
        # Placeholder implementation
        print(f"Creating event: {event_data}")
        return True
    
    def sync_events(self) -> bool:
        """Sync events between partners."""
        if not self.service:
            return False
        
        # Placeholder implementation
        print("Syncing events between partners")
        return True
    
    def _get_mock_events(self, days_ahead: int) -> List[Dict[str, Any]]:
        """Get mock events for testing and development."""
        now = datetime.now()
        
        mock_events = [
            {
                "summary": "Team Meeting",
                "start": now + timedelta(hours=1),
                "end": now + timedelta(hours=2),
                "description": "Weekly team standup meeting",
                "location": "Conference Room A"
            },
            {
                "summary": "Date Night Planning",
                "start": now + timedelta(days=1),
                "end": now + timedelta(days=1, hours=2),
                "description": "Planning our next virtual date night",
                "location": "Virtual"
            },
            {
                "summary": "Anniversary Reminder",
                "start": now + timedelta(days=5),
                "end": now + timedelta(days=5, hours=1),
                "description": "Our relationship anniversary is coming up!",
                "location": "Virtual"
            },
            {
                "summary": "Work Deadline",
                "start": now + timedelta(days=2, hours=9),
                "end": now + timedelta(days=2, hours=17),
                "description": "Project deadline - busy day ahead",
                "location": "Office"
            },
            {
                "summary": "Study Session",
                "start": now + timedelta(days=3, hours=19),
                "end": now + timedelta(days=3, hours=21),
                "description": "Exam preparation",
                "location": "Library"
            },
            {
                "summary": "Travel Day",
                "start": now + timedelta(days=7),
                "end": now + timedelta(days=7, hours=8),
                "description": "Business trip to New York",
                "location": "Airport"
            }
        ]
        
        # Filter events within the specified days ahead
        end_date = now + timedelta(days=days_ahead)
        return [event for event in mock_events if event['start'] <= end_date]
    
    def _get_next_free_time(self, events: List[Dict[str, Any]]) -> Optional[datetime]:
        """Get the next free time based on events."""
        now = datetime.now()
        current_events = [e for e in events if e.get('start', now) <= now <= e.get('end', now)]
        
        if not current_events:
            return now
        
        # Find the end time of the current event
        current_event = current_events[0]
        return current_event.get('end', now + timedelta(hours=1))
    
    def _detect_busy_periods(self, events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect busy periods from events."""
        return self.detect_busy_periods(events)
    
    def _determine_availability_status(self, current_events: List[Dict[str, Any]]) -> str:
        """Determine availability status based on current events."""
        if not current_events:
            return 'available'
        
        event = current_events[0]
        summary = event.get('summary', '').lower()
        
        if any(word in summary for word in ['meeting', 'call', 'interview']):
            return 'unavailable'
        elif any(word in summary for word in ['work', 'study', 'exam']):
            return 'busy'
        elif any(word in summary for word in ['sleep', 'nap', 'rest']):
            return 'unavailable'
        else:
            return 'busy'
    
    def _categorize_event(self, summary: str) -> str:
        """Categorize event type for AI context."""
        summary_lower = summary.lower()
        
        if any(word in summary_lower for word in ['meeting', 'call', 'interview']):
            return 'meeting'
        elif any(word in summary_lower for word in ['work', 'office', 'project']):
            return 'work'
        elif any(word in summary_lower for word in ['study', 'exam', 'class']):
            return 'study'
        elif any(word in summary_lower for word in ['date', 'anniversary', 'celebration']):
            return 'personal'
        elif any(word in summary_lower for word in ['travel', 'flight', 'trip']):
            return 'travel'
        else:
            return 'other'
    
    def _get_event_stress_level(self, event: Dict[str, Any]) -> str:
        """Determine stress level of an event."""
        summary = event.get('summary', '').lower()
        description = event.get('description', '').lower()
        
        high_stress_words = ['deadline', 'exam', 'interview', 'presentation', 'urgent']
        medium_stress_words = ['meeting', 'work', 'project', 'review']
        
        if any(word in summary + ' ' + description for word in high_stress_words):
            return 'high'
        elif any(word in summary + ' ' + description for word in medium_stress_words):
            return 'medium'
        else:
            return 'low'
    
    def _get_event_emotion(self, event: Dict[str, Any]) -> str:
        """Determine emotional context of an event."""
        summary = event.get('summary', '').lower()
        
        positive_words = ['celebration', 'anniversary', 'date', 'fun', 'party']
        negative_words = ['deadline', 'exam', 'stress', 'urgent']
        neutral_words = ['meeting', 'work', 'study', 'appointment']
        
        if any(word in summary for word in positive_words):
            return 'positive'
        elif any(word in summary for word in negative_words):
            return 'negative'
        else:
            return 'neutral'
    
    def _get_event_duration(self, event: Dict[str, Any]) -> str:
        """Get duration category of an event."""
        start = event.get('start', datetime.now())
        end = event.get('end', start + timedelta(hours=1))
        duration = end - start
        
        if duration <= timedelta(minutes=30):
            return 'short'
        elif duration <= timedelta(hours=2):
            return 'medium'
        else:
            return 'long'
    
    def _is_important_event(self, event: Dict[str, Any]) -> bool:
        """Determine if an event is important."""
        summary = event.get('summary', '').lower()
        important_keywords = ['anniversary', 'deadline', 'exam', 'interview', 'presentation']
        return any(keyword in summary for keyword in important_keywords)
    
    def _suggest_message_timing(self, event: Dict[str, Any]) -> str:
        """Suggest when to send messages relative to an event."""
        event_type = self._categorize_event(event.get('summary', ''))
        
        if event_type == 'meeting':
            return 'after'
        elif event_type == 'work':
            return 'before_or_after'
        elif event_type == 'study':
            return 'after'
        elif event_type == 'personal':
            return 'before'
        else:
            return 'flexible'
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract relevant keywords from event text."""
        # Simple keyword extraction
        words = text.lower().split()
        relevant_words = []
        
        for word in words:
            if len(word) > 3 and word not in ['the', 'and', 'for', 'with', 'from']:
                relevant_words.append(word)
        
        return relevant_words[:10]  # Limit to 10 keywords

# Global calendar service instance
calendar_service = CalendarService()
