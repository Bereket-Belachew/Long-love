"""
Free AI service using Hugging Face's free API for message generation.
"""

import requests
import json
import random
from typing import Optional
from app.config import settings

class FreeAIService:
    def __init__(self):
        # Hugging Face free API endpoint
        self.api_url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"
        self.headers = {"Authorization": "Bearer hf_your_token_here"}  # Optional token for higher limits
    
    def generate_message(self, context: str, tone: str = "caring") -> str:
        """
        Generate a message using improved templates and logic.
        """
        try:
            # Use improved template-based generation
            return self._generate_smart_message(context, tone)
            
        except Exception as e:
            return self._generate_fallback_message(context, tone)
    
    def _generate_smart_message(self, context: str, tone: str) -> str:
        """
        Generate a smart message using contextual templates.
        """
        # Clean and normalize context
        context = context.lower().strip() if context else ""
        
        # Define smart templates based on context and tone
        templates = self._get_smart_templates(context, tone)
        
        # Select appropriate template
        selected_template = random.choice(templates)
        
        # Fill in the template with context
        return self._fill_template(selected_template, context, tone)
    
    def _get_smart_templates(self, context: str, tone: str) -> list:
        """
        Get appropriate templates based on context and tone.
        """
        # Context-based template selection
        if any(word in context for word in ['work', 'job', 'office', 'meeting', 'busy']):
            work_templates = {
                "caring": [
                    "Hope your work day is going smoothly! You're doing amazing things. 💪",
                    "Thinking of you during your busy work day. You're incredible!",
                    "Sending you positive energy for your work day. You've got this!",
                    "Hope work is treating you well today. You're so talented!",
                    "Missing you during your work day. Can't wait to hear about it!"
                ],
                "romantic": [
                    "You're the best part of my day, even when you're busy at work. Love you! 💕",
                    "Every moment you're at work, I'm thinking about how amazing you are.",
                    "Work can't keep us apart. You're always in my heart! 💖",
                    "Hope your work day is going well, my love. You're incredible!",
                    "Counting down until you're done with work so we can talk! 💕"
                ],
                "playful": [
                    "Hope your work day is going great! Ready for some fun when you're done? 😊",
                    "Working hard or hardly working? 😄 Hope your day is awesome!",
                    "Missing your smile at work! Hope you're having a good day!",
                    "Hope work is going smoothly! Can't wait to hear about your day!",
                    "You're crushing it at work! Hope your day is amazing! 💫"
                ],
                "supportive": [
                    "You're doing amazing work! Hope your day is productive and fulfilling.",
                    "Sending you strength and focus for your work day. You're incredible!",
                    "Hope your work day is going smoothly. You're so capable!",
                    "You're handling everything so well at work. Proud of you!",
                    "Hope your work day is treating you kindly. You deserve the best!"
                ]
            }
            return work_templates.get(tone, work_templates["caring"])
        
        elif any(word in context for word in ['miss', 'missing', 'away', 'distance']):
            miss_templates = {
                "caring": [
                    "I miss you so much! Distance makes the heart grow fonder. 💕",
                    "Missing you every single day. You mean the world to me!",
                    "Distance can't diminish what we have. I miss you! 💖",
                    "Every day apart makes me appreciate you more. Missing you!",
                    "I miss your smile, your laugh, everything about you! 💕"
                ],
                "romantic": [
                    "Distance means nothing when you mean everything. I miss you! 💖",
                    "Missing you is like missing a part of my heart. Love you!",
                    "Every moment apart feels like forever. I miss you so much! 💕",
                    "You're always on my mind and in my heart. Missing you!",
                    "Distance can't stop my love for you. I miss you! 💖"
                ],
                "playful": [
                    "Missing you like crazy! Can't wait to see you again! 😊",
                    "Distance is just a test of how far love can travel! Missing you!",
                    "Missing your amazing self! Hope you're having a great day! 💫",
                    "Can't wait to be together again! Missing you! 😊",
                    "Missing you and all the fun we have together! 💕"
                ],
                "supportive": [
                    "Missing you, but I know distance makes us stronger. You're amazing!",
                    "Every day apart makes our bond stronger. Missing you!",
                    "Distance is temporary, but our love is forever. Missing you!",
                    "Missing you, but I'm so proud of everything you're doing!",
                    "Distance can't break what we have. Missing you! 💪"
                ]
            }
            return miss_templates.get(tone, miss_templates["caring"])
        
        elif any(word in context for word in ['tired', 'exhausted', 'stressed', 'difficult', 'hard']):
            support_templates = {
                "caring": [
                    "I'm here for you through everything. You're stronger than you know! 💪",
                    "Sending you lots of love and positive energy. You've got this!",
                    "You're doing amazing, even when things are tough. I believe in you!",
                    "Hope you're taking care of yourself. You deserve all the good things!",
                    "Sending you warm hugs and positive vibes! You're incredible! 💕"
                ],
                "romantic": [
                    "You're my hero, even when you're tired. Love you so much! 💖",
                    "Through good times and tough times, I love you completely!",
                    "You're amazing, even when you're stressed. Love you! 💕",
                    "My love for you grows stronger every day, especially during tough times!",
                    "You're my everything, through thick and thin. Love you! 💖"
                ],
                "playful": [
                    "Hope you're taking time to rest and recharge! You're awesome! 😊",
                    "Even superheroes need breaks! Hope you're taking care of yourself!",
                    "Sending you energy and good vibes! You're amazing! 💫",
                    "Hope you're finding moments of joy in your day! You're incredible!",
                    "You're doing great! Hope you're taking time for yourself! 😊"
                ],
                "supportive": [
                    "You're handling everything so well. I'm so proud of you!",
                    "You're stronger than you know. You've got this! 💪",
                    "Hope you're taking care of yourself. You deserve the best!",
                    "You're doing amazing things. Don't forget to rest!",
                    "You're incredible, even when things are tough. Keep going! 💪"
                ]
            }
            return support_templates.get(tone, support_templates["caring"])
        
        else:
            # General templates
            general_templates = {
                "caring": [
                    "Thinking of you and hoping your day is wonderful! 💕",
                    "Sending you lots of love and positive energy!",
                    "Hope your day is as amazing as you are! 💖",
                    "You're always on my mind. Hope you're doing well!",
                    "Sending you warm hugs and good vibes! 💕"
                ],
                "romantic": [
                    "You're the best part of my day. Love you! 💖",
                    "Every moment with you is a gift. Love you so much!",
                    "You're my favorite person in the world. Love you! 💕",
                    "My love for you grows stronger every day! 💖",
                    "You're my everything. Love you completely! 💕"
                ],
                "playful": [
                    "Hope your day is going great! Ready for some fun? 😊",
                    "You're awesome! Hope you're having an amazing day!",
                    "Sending you good vibes and big smiles! 😊",
                    "Hope your day is filled with joy and laughter! 💫",
                    "You're incredible! Hope you're having the best day! 😊"
                ],
                "supportive": [
                    "You're doing amazing things! Hope your day is wonderful!",
                    "Sending you strength and positive energy! You've got this!",
                    "Hope your day is treating you kindly. You deserve the best!",
                    "You're so capable and amazing! Hope your day is great!",
                    "Sending you love and support! You're incredible! 💪"
                ]
            }
            return general_templates.get(tone, general_templates["caring"])
    
    def _fill_template(self, template: str, context: str, tone: str) -> str:
        """
        Fill in template with context information.
        """
        # Simple template filling - could be enhanced
        if "{context}" in template:
            return template.replace("{context}", context)
        return template
    
    def _generate_fallback_message(self, context: str, tone: str) -> str:
        """
        Generate a simple fallback message.
        """
        fallbacks = [
            "Thinking of you and hoping your day is wonderful! 💕",
            "Sending you lots of love and positive energy!",
            "Hope your day is as amazing as you are! 💖",
            "You're always on my mind. Hope you're doing well!",
            "Sending you warm hugs and good vibes! 💕"
        ]
        return random.choice(fallbacks)
    
    def generate_status_update(self, sender_name: str = "Your partner") -> str:
        """
        Generate a status update message.
        """
        status_templates = [
            f"Just wanted to let you know I'm thinking of you! Hope your day is amazing! 💕",
            f"Having a good day and wishing you were here! Missing you! 💖",
            f"Hope your day is going wonderfully! You're always on my mind!",
            f"Sending you lots of love and positive energy! Hope you're doing great! 💕",
            f"Thinking of you and hoping your day is as wonderful as you are! 💖",
            f"Just a quick check-in to say I love you and hope you're having a great day!",
            f"Missing you and hoping your day is filled with joy and laughter! 💕",
            f"Sending you warm hugs and good vibes! Hope everything is going well! 💖"
        ]
        return random.choice(status_templates)
    
    def get_available_templates(self) -> dict:
        """
        Get available AI message templates.
        """
        return {
            "tones": ["caring", "romantic", "playful", "supportive"],
            "contexts": ["work", "missing", "tired", "general"],
            "examples": {
                "caring": "Hope your day is going smoothly! You're doing amazing things. 💪",
                "romantic": "You're the best part of my day. Love you! 💖",
                "playful": "Hope your day is going great! Ready for some fun? 😊",
                "supportive": "You're doing amazing things! Hope your day is wonderful!"
            }
        }

# Global free AI service instance
free_ai_service = FreeAIService()
