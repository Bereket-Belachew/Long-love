"""
Utility functions for AI message processing and validation.
"""

import re
import time
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from app.models.ai_message import AIMessageContext, AIScenarioType

class AIMessageUtils:
    """Utility class for AI message processing and validation."""
    
    def __init__(self):
        self.inappropriate_patterns = [
            r'\b(?:hate|kill|die|suicide|self-harm)\b',
            r'\b(?:fuck|shit|damn|hell)\b',
            r'\b(?:stupid|idiot|moron|dumb)\b'
        ]
        self.emoji_pattern = re.compile(r'[^\w\s]')
        self.max_message_length = 500
        self.min_message_length = 10
    
    def validate_message_content(self, message: str) -> Dict[str, Any]:
        """Validate AI-generated message content."""
        validation_result = {
            'is_valid': True,
            'issues': [],
            'warnings': [],
            'suggestions': []
        }
        
        if not message or not message.strip():
            validation_result['is_valid'] = False
            validation_result['issues'].append("Message is empty")
            return validation_result
        
        # Check message length
        length_validation = self.check_message_length(message)
        if not length_validation['is_valid']:
            validation_result['is_valid'] = False
            validation_result['issues'].extend(length_validation['issues'])
        else:
            validation_result['warnings'].extend(length_validation['warnings'])
        
        # Check for inappropriate content
        content_validation = self.detect_inappropriate_content(message)
        if not content_validation['is_appropriate']:
            validation_result['is_valid'] = False
            validation_result['issues'].extend(content_validation['issues'])
        
        # Check message structure
        structure_validation = self.check_message_structure(message)
        validation_result['warnings'].extend(structure_validation['warnings'])
        validation_result['suggestions'].extend(structure_validation['suggestions'])
        
        return validation_result
    
    def sanitize_ai_output(self, message: str) -> str:
        """Sanitize AI-generated message output."""
        if not message:
            return ""
        
        # Remove excessive whitespace
        message = re.sub(r'\s+', ' ', message.strip())
        
        # Remove excessive punctuation
        message = re.sub(r'[!]{2,}', '!', message)
        message = re.sub(r'[?]{2,}', '?', message)
        message = re.sub(r'[.]{2,}', '.', message)
        
        # Ensure proper sentence structure
        if not message.endswith(('.', '!', '?')):
            message += '.'
        
        return message
    
    def detect_inappropriate_content(self, message: str) -> Dict[str, Any]:
        """Detect inappropriate content in messages."""
        result = {
            'is_appropriate': True,
            'issues': [],
            'severity': 'low'
        }
        
        message_lower = message.lower()
        
        # Check for inappropriate patterns
        for pattern in self.inappropriate_patterns:
            if re.search(pattern, message_lower):
                result['is_appropriate'] = False
                result['issues'].append(f"Inappropriate content detected: {pattern}")
                result['severity'] = 'high'
                break
        
        # Check for excessive negativity
        negative_words = ['hate', 'terrible', 'awful', 'horrible', 'worst']
        negative_count = sum(1 for word in negative_words if word in message_lower)
        
        if negative_count > 2:
            result['issues'].append("Excessive negative language detected")
            result['severity'] = 'medium'
        
        return result
    
    def format_message_for_display(self, message: str, context: AIMessageContext) -> str:
        """Format message for display with proper styling."""
        if not message:
            return ""
        
        # Add appropriate emojis based on context
        formatted_message = self._add_contextual_emojis(message, context)
        
        # Format based on message type
        if context.is_anniversary:
            formatted_message = f"💕 {formatted_message}"
        elif context.partner_stressed:
            formatted_message = f"🤗 {formatted_message}"
        elif context.suggest_game:
            formatted_message = f"🎮 {formatted_message}"
        
        return formatted_message
    
    def calculate_message_sentiment(self, message: str) -> Dict[str, Any]:
        """Calculate sentiment of a message."""
        positive_words = ['love', 'happy', 'excited', 'wonderful', 'amazing', 'beautiful', 'great', 'fantastic']
        negative_words = ['sad', 'worried', 'stressed', 'tired', 'difficult', 'hard', 'bad', 'terrible']
        neutral_words = ['okay', 'fine', 'normal', 'regular', 'usual', 'standard']
        
        message_lower = message.lower()
        
        positive_count = sum(1 for word in positive_words if word in message_lower)
        negative_count = sum(1 for word in negative_words if word in message_lower)
        neutral_count = sum(1 for word in neutral_words if word in message_lower)
        
        total_words = len(message.split())
        sentiment_score = (positive_count - negative_count) / max(total_words, 1)
        
        if sentiment_score > 0.1:
            sentiment = 'positive'
        elif sentiment_score < -0.1:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        return {
            'sentiment': sentiment,
            'score': sentiment_score,
            'positive_words': positive_count,
            'negative_words': negative_count,
            'neutral_words': neutral_count
        }
    
    def extract_key_topics(self, message: str) -> List[str]:
        """Extract key topics from a message."""
        # Simple topic extraction based on common relationship topics
        topic_keywords = {
            'work': ['work', 'job', 'office', 'meeting', 'project', 'deadline'],
            'family': ['family', 'parents', 'siblings', 'relatives'],
            'travel': ['travel', 'trip', 'vacation', 'flight', 'hotel'],
            'food': ['food', 'eat', 'dinner', 'lunch', 'breakfast', 'restaurant'],
            'health': ['health', 'sick', 'doctor', 'medicine', 'exercise'],
            'hobbies': ['hobby', 'game', 'movie', 'music', 'book', 'sport'],
            'relationship': ['love', 'miss', 'together', 'visit', 'anniversary'],
            'future': ['future', 'plan', 'goal', 'dream', 'hope', 'wish']
        }
        
        message_lower = message.lower()
        found_topics = []
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                found_topics.append(topic)
        
        return found_topics
    
    def check_message_length(self, message: str) -> Dict[str, Any]:
        """Check if message length is appropriate."""
        result = {
            'is_valid': True,
            'issues': [],
            'warnings': []
        }
        
        length = len(message.strip())
        
        if length < self.min_message_length:
            result['is_valid'] = False
            result['issues'].append(f"Message too short (minimum {self.min_message_length} characters)")
        elif length > self.max_message_length:
            result['is_valid'] = False
            result['issues'].append(f"Message too long (maximum {self.max_message_length} characters)")
        elif length < 20:
            result['warnings'].append("Message is quite short, consider adding more detail")
        elif length > 300:
            result['warnings'].append("Message is quite long, consider making it more concise")
        
        return result
    
    def check_message_structure(self, message: str) -> Dict[str, Any]:
        """Check message structure and grammar."""
        result = {
            'warnings': [],
            'suggestions': []
        }
        
        # Check for proper sentence structure
        if not message.strip():
            result['warnings'].append("Message is empty")
            return result
        
        # Check for proper capitalization
        if not message[0].isupper():
            result['suggestions'].append("Consider capitalizing the first letter")
        
        # Check for proper ending punctuation
        if not message.rstrip()[-1] in '.!?':
            result['suggestions'].append("Consider adding proper ending punctuation")
        
        # Check for excessive repetition
        words = message.lower().split()
        if len(words) > 3:
            word_counts = {}
            for word in words:
                word_counts[word] = word_counts.get(word, 0) + 1
            
            for word, count in word_counts.items():
                if count > 3 and len(word) > 2:
                    result['warnings'].append(f"Word '{word}' appears {count} times, consider varying vocabulary")
        
        return result
    
    def ensure_appropriate_tone(self, message: str, scenario: AIScenarioType) -> str:
        """Ensure message tone is appropriate for the scenario."""
        if not message:
            return message
        
        message_lower = message.lower()
        
        # Adjust tone based on scenario
        if scenario == AIScenarioType.SUPPORTIVE:
            # Ensure supportive language
            if not any(word in message_lower for word in ['support', 'care', 'here', 'understand']):
                message = f"I'm here for you. {message}"
        
        elif scenario == AIScenarioType.ROMANTIC:
            # Ensure romantic language
            if not any(word in message_lower for word in ['love', 'miss', 'heart', 'special']):
                message = f"I love you. {message}"
        
        elif scenario == AIScenarioType.PLAYFUL:
            # Ensure playful language
            if not any(word in message_lower for word in ['fun', 'laugh', 'game', 'play']):
                message = f"Let's have some fun! {message}"
        
        return message
    
    def generate_message_metadata(self, message: str, context: AIMessageContext, 
                                scenario: AIScenarioType) -> Dict[str, Any]:
        """Generate metadata for a message."""
        metadata = {
            'timestamp': datetime.now(),
            'scenario': scenario.value,
            'message_length': len(message),
            'word_count': len(message.split()),
            'sentiment': self.calculate_message_sentiment(message),
            'topics': self.extract_key_topics(message),
            'context_applied': {
                'calendar_events': len(context.calendar_events or []),
                'has_mood': bool(context.user_mood),
                'is_special_occasion': bool(context.special_occasions),
                'time_of_day': context.time_of_day
            }
        }
        
        return metadata
    
    def track_ai_usage(self, user_id: str, scenario: AIScenarioType, 
                      generation_time: float, success: bool) -> Dict[str, Any]:
        """Track AI usage statistics."""
        usage_record = {
            'user_id': user_id,
            'scenario': scenario.value,
            'timestamp': datetime.now(),
            'generation_time': generation_time,
            'success': success,
            'api_calls': 1 if success else 0
        }
        
        return usage_record
    
    def log_generation_metrics(self, message: str, context: AIMessageContext, 
                              scenario: AIScenarioType, generation_time: float) -> Dict[str, Any]:
        """Log metrics for AI message generation."""
        metrics = {
            'timestamp': datetime.now(),
            'scenario': scenario.value,
            'generation_time': generation_time,
            'message_quality': {
                'length': len(message),
                'sentiment': self.calculate_message_sentiment(message),
                'topics': self.extract_key_topics(message)
            },
            'context_complexity': {
                'calendar_events_count': len(context.calendar_events or []),
                'has_relationship_context': bool(context.relationship_duration),
                'has_mood_context': bool(context.user_mood),
                'has_special_occasions': bool(context.special_occasions)
            },
            'performance': {
                'tokens_estimated': len(message.split()) * 1.3,  # Rough estimation
                'complexity_score': self._calculate_context_complexity(context)
            }
        }
        
        return metrics
    
    def _add_contextual_emojis(self, message: str, context: AIMessageContext) -> str:
        """Add appropriate emojis based on context."""
        emoji_map = {
            'morning': '🌅',
            'afternoon': '☀️',
            'evening': '🌆',
            'night': '🌙',
            'romantic': '💕',
            'supportive': '🤗',
            'playful': '😄',
            'busy': '💼',
            'travel': '✈️',
            'celebration': '🎉'
        }
        
        # Add time-based emoji
        if context.time_of_day:
            emoji = emoji_map.get(context.time_of_day, '')
            if emoji and emoji not in message:
                message = f"{emoji} {message}"
        
        # Add context-based emojis
        if context.is_anniversary:
            message = f"💕 {message}"
        elif context.partner_stressed:
            message = f"🤗 {message}"
        elif context.suggest_game:
            message = f"🎮 {message}"
        
        return message
    
    def _calculate_context_complexity(self, context: AIMessageContext) -> float:
        """Calculate complexity score of context."""
        complexity = 0.0
        
        # Base complexity
        complexity += 0.1
        
        # Calendar events complexity
        if context.calendar_events:
            complexity += min(0.3, len(context.calendar_events) * 0.1)
        
        # Relationship context complexity
        if context.relationship_duration:
            complexity += 0.2
        
        # Mood context complexity
        if context.user_mood:
            complexity += 0.1
        
        # Special occasions complexity
        if context.special_occasions:
            complexity += min(0.2, len(context.special_occasions) * 0.1)
        
        # Previous messages complexity
        if context.previous_messages:
            complexity += min(0.2, len(context.previous_messages) * 0.05)
        
        return min(1.0, complexity)
    
    def validate_context_completeness(self, context: AIMessageContext) -> Dict[str, Any]:
        """Validate completeness of context information."""
        validation = {
            'is_complete': True,
            'missing_elements': [],
            'completeness_score': 0.0
        }
        
        required_elements = [
            ('calendar_events', 'Calendar events'),
            ('user_mood', 'User mood'),
            ('time_of_day', 'Time of day'),
            ('relationship_duration', 'Relationship duration')
        ]
        
        present_elements = 0
        total_elements = len(required_elements)
        
        for element, description in required_elements:
            if getattr(context, element, None):
                present_elements += 1
            else:
                validation['missing_elements'].append(description)
        
        validation['completeness_score'] = present_elements / total_elements
        validation['is_complete'] = validation['completeness_score'] >= 0.5
        
        return validation
    
    def optimize_message_for_scenario(self, message: str, scenario: AIScenarioType) -> str:
        """Optimize message for specific scenario."""
        if not message:
            return message
        
        optimized_message = message
        
        if scenario == AIScenarioType.UNAVAILABLE:
            # Keep it brief and clear
            if len(message) > 100:
                optimized_message = self._truncate_message(message, 100)
        
        elif scenario == AIScenarioType.ROMANTIC:
            # Add romantic elements if missing
            if not any(word in message.lower() for word in ['love', 'miss', 'heart']):
                optimized_message = f"I love you. {message}"
        
        elif scenario == AIScenarioType.SUPPORTIVE:
            # Ensure supportive tone
            if not any(word in message.lower() for word in ['support', 'care', 'here']):
                optimized_message = f"I'm here for you. {message}"
        
        return optimized_message
    
    def _truncate_message(self, message: str, max_length: int) -> str:
        """Truncate message while preserving sentence structure."""
        if len(message) <= max_length:
            return message
        
        # Find the last complete sentence within the limit
        truncated = message[:max_length]
        last_period = truncated.rfind('.')
        last_exclamation = truncated.rfind('!')
        last_question = truncated.rfind('?')
        
        last_sentence_end = max(last_period, last_exclamation, last_question)
        
        if last_sentence_end > max_length * 0.7:  # If we can keep most of the message
            return message[:last_sentence_end + 1]
        else:
            return message[:max_length - 3] + "..."
