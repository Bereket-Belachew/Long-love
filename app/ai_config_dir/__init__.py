"""
Configuration package for the Long Love application.
"""

from .ai_config import AIConfig, AIModelType, get_ai_config, default_ai_config

__all__ = [
    "AIConfig",
    "AIModelType", 
    "get_ai_config",
    "default_ai_config"
]
