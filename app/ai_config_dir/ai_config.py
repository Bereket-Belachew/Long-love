"""
AI configuration file for service settings and prompt templates.
"""

from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum

class AIModelType(str, Enum):
    """Available AI models."""
    GPT_3_5_TURBO = "gpt-3.5-turbo"
    GPT_4 = "gpt-4"
    GPT_4_TURBO = "gpt-4-turbo-preview"

class AIConfig(BaseModel):
    """Configuration for AI services."""
    
    # Model Configuration
    model_preference: AIModelType = Field(default=AIModelType.GPT_3_5_TURBO, description="Preferred AI model")
    temperature_default: float = Field(default=0.7, description="Default temperature for generation")
    temperature_unavailable: float = Field(default=0.6, description="Temperature for unavailable responses")
    temperature_romantic: float = Field(default=0.8, description="Temperature for romantic messages")
    temperature_supportive: float = Field(default=0.6, description="Temperature for supportive messages")
    temperature_playful: float = Field(default=0.9, description="Temperature for playful messages")
    
    # Token Limits
    max_tokens_default: int = Field(default=200, description="Default max tokens")
    max_tokens_unavailable: int = Field(default=150, description="Max tokens for unavailable responses")
    max_tokens_romantic: int = Field(default=250, description="Max tokens for romantic messages")
    max_tokens_supportive: int = Field(default=200, description="Max tokens for supportive messages")
    max_tokens_playful: int = Field(default=180, description="Max tokens for playful messages")
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(default=60, description="Rate limit per minute")
    rate_limit_per_hour: int = Field(default=1000, description="Rate limit per hour")
    rate_limit_per_day: int = Field(default=10000, description="Rate limit per day")
    
    # Caching
    cache_enabled: bool = Field(default=True, description="Enable response caching")
    cache_ttl_seconds: int = Field(default=300, description="Cache TTL in seconds")
    cache_max_size: int = Field(default=1000, description="Maximum cache size")
    
    # Context Configuration
    context_history_limit: int = Field(default=10, description="Maximum conversation history for context")
    context_calendar_days: int = Field(default=3, description="Days of calendar events to include")
    context_relationship_months: int = Field(default=6, description="Months of relationship data to include")
    
    # Scenario Weights
    scenario_weights: Dict[str, float] = Field(
        default={
            "unavailable": 1.0,
            "busy": 1.0,
            "general_update": 1.0,
            "romantic": 1.2,
            "supportive": 1.1,
            "playful": 0.9
        },
        description="Weights for different scenarios"
    )
    
    # Context Importance Factors
    context_importance: Dict[str, float] = Field(
        default={
            "calendar_events": 0.8,
            "user_mood": 0.7,
            "relationship_status": 0.9,
            "time_of_day": 0.6,
            "previous_messages": 0.8,
            "special_occasions": 0.9,
            "partner_mood": 0.7
        },
        description="Importance factors for different context elements"
    )
    
    # Fallback Behavior
    fallback_enabled: bool = Field(default=True, description="Enable fallback responses")
    fallback_message: str = Field(
        default="I'm thinking of you! How was your day?",
        description="Default fallback message"
    )
    fallback_scenarios: List[str] = Field(
        default=["general_update", "supportive"],
        description="Fallback scenarios to try"
    )
    
    # Prompt Template Configuration
    prompt_template_version: str = Field(default="1.0", description="Prompt template version")
    prompt_template_cache: bool = Field(default=True, description="Cache prompt templates")
    prompt_template_validation: bool = Field(default=True, description="Validate prompt templates")
    
    # A/B Testing Configuration
    ab_testing_enabled: bool = Field(default=False, description="Enable A/B testing")
    ab_test_variants: Dict[str, float] = Field(
        default={
            "variant_a": 0.5,
            "variant_b": 0.5
        },
        description="A/B test variant distribution"
    )
    
    # Quality Control
    quality_threshold: float = Field(default=0.6, description="Minimum quality threshold")
    quality_validation: bool = Field(default=True, description="Enable quality validation")
    inappropriate_content_filter: bool = Field(default=True, description="Filter inappropriate content")
    
    # Testing Configuration
    testing_enabled: bool = Field(default=True, description="Enable AI testing features")
    testing_scenarios: List[str] = Field(
        default=["unavailable", "busy", "general_update", "romantic", "supportive", "playful"],
        description="Scenarios to include in testing"
    )
    testing_iterations: int = Field(default=3, description="Number of test iterations")
    testing_benchmark_enabled: bool = Field(default=True, description="Enable response time benchmarking")
    
    # Usage Tracking
    usage_tracking_enabled: bool = Field(default=True, description="Enable usage tracking")
    usage_analytics: bool = Field(default=True, description="Enable usage analytics")
    usage_retention_days: int = Field(default=30, description="Days to retain usage data")
    
    # Privacy and Security
    privacy_mode: bool = Field(default=True, description="Enable privacy mode")
    data_encryption: bool = Field(default=True, description="Encrypt sensitive data")
    anonymize_context: bool = Field(default=False, description="Anonymize context data")
    
    # Performance Optimization
    async_generation: bool = Field(default=True, description="Use async generation")
    batch_processing: bool = Field(default=False, description="Enable batch processing")
    connection_pooling: bool = Field(default=True, description="Use connection pooling")
    
    # Monitoring and Logging
    monitoring_enabled: bool = Field(default=True, description="Enable monitoring")
    log_generation_requests: bool = Field(default=True, description="Log generation requests")
    log_performance_metrics: bool = Field(default=True, description="Log performance metrics")
    alert_on_errors: bool = Field(default=True, description="Alert on generation errors")
    
    # Customization
    custom_prompts_enabled: bool = Field(default=True, description="Allow custom prompts")
    user_preferences_enabled: bool = Field(default=True, description="Enable user preferences")
    personalization_level: str = Field(default="medium", description="Personalization level: low, medium, high")
    
    def get_model_config(self, scenario: str) -> Dict[str, Any]:
        """Get model configuration for a specific scenario."""
        return {
            "model": self.model_preference.value,
            "temperature": self._get_temperature_for_scenario(scenario),
            "max_tokens": self._get_max_tokens_for_scenario(scenario)
        }
    
    def get_context_config(self) -> Dict[str, Any]:
        """Get context configuration."""
        return {
            "history_limit": self.context_history_limit,
            "calendar_days": self.context_calendar_days,
            "relationship_months": self.context_relationship_months,
            "importance_factors": self.context_importance
        }
    
    def get_rate_limit_config(self) -> Dict[str, int]:
        """Get rate limiting configuration."""
        return {
            "per_minute": self.rate_limit_per_minute,
            "per_hour": self.rate_limit_per_hour,
            "per_day": self.rate_limit_per_day
        }
    
    def get_cache_config(self) -> Dict[str, Any]:
        """Get caching configuration."""
        return {
            "enabled": self.cache_enabled,
            "ttl_seconds": self.cache_ttl_seconds,
            "max_size": self.cache_max_size
        }
    
    def get_quality_config(self) -> Dict[str, Any]:
        """Get quality control configuration."""
        return {
            "threshold": self.quality_threshold,
            "validation_enabled": self.quality_validation,
            "content_filter": self.inappropriate_content_filter
        }
    
    def get_testing_config(self) -> Dict[str, Any]:
        """Get testing configuration."""
        return {
            "enabled": self.testing_enabled,
            "scenarios": self.testing_scenarios,
            "iterations": self.testing_iterations,
            "benchmark_enabled": self.testing_benchmark_enabled
        }
    
    def _get_temperature_for_scenario(self, scenario: str) -> float:
        """Get temperature setting for a specific scenario."""
        temperature_map = {
            "unavailable": self.temperature_unavailable,
            "romantic": self.temperature_romantic,
            "supportive": self.temperature_supportive,
            "playful": self.temperature_playful
        }
        return temperature_map.get(scenario, self.temperature_default)
    
    def _get_max_tokens_for_scenario(self, scenario: str) -> int:
        """Get max tokens setting for a specific scenario."""
        tokens_map = {
            "unavailable": self.max_tokens_unavailable,
            "romantic": self.max_tokens_romantic,
            "supportive": self.max_tokens_supportive,
            "playful": self.max_tokens_playful
        }
        return tokens_map.get(scenario, self.max_tokens_default)
    
    def validate_config(self) -> List[str]:
        """Validate configuration and return any issues."""
        issues = []
        
        # Validate temperature values
        if not (0.0 <= self.temperature_default <= 2.0):
            issues.append("temperature_default must be between 0.0 and 2.0")
        
        # Validate token limits
        if self.max_tokens_default <= 0:
            issues.append("max_tokens_default must be positive")
        
        # Validate rate limits
        if self.rate_limit_per_minute <= 0:
            issues.append("rate_limit_per_minute must be positive")
        
        # Validate scenario weights
        for scenario, weight in self.scenario_weights.items():
            if weight <= 0:
                issues.append(f"scenario_weights[{scenario}] must be positive")
        
        # Validate context importance factors
        for context, importance in self.context_importance.items():
            if not (0.0 <= importance <= 1.0):
                issues.append(f"context_importance[{context}] must be between 0.0 and 1.0")
        
        return issues
    
    def get_scenario_weight(self, scenario: str) -> float:
        """Get weight for a specific scenario."""
        return self.scenario_weights.get(scenario, 1.0)
    
    def get_context_importance(self, context_type: str) -> float:
        """Get importance factor for a specific context type."""
        return self.context_importance.get(context_type, 0.5)
    
    def is_scenario_enabled(self, scenario: str) -> bool:
        """Check if a scenario is enabled."""
        return scenario in self.scenario_weights
    
    def get_fallback_scenarios(self) -> List[str]:
        """Get list of fallback scenarios."""
        return self.fallback_scenarios
    
    def should_use_cache(self) -> bool:
        """Check if caching should be used."""
        return self.cache_enabled
    
    def should_validate_quality(self) -> bool:
        """Check if quality validation should be performed."""
        return self.quality_validation
    
    def should_track_usage(self) -> bool:
        """Check if usage should be tracked."""
        return self.usage_tracking_enabled

# Default AI configuration
default_ai_config = AIConfig()

# Environment-specific configurations
def get_ai_config() -> AIConfig:
    """Get AI configuration based on environment."""
    import os
    
    # Check for environment-specific overrides
    config = AIConfig()
    
    # Override with environment variables if available
    if os.getenv("AI_MODEL_PREFERENCE"):
        config.model_preference = AIModelType(os.getenv("AI_MODEL_PREFERENCE"))
    
    if os.getenv("AI_TEMPERATURE_DEFAULT"):
        config.temperature_default = float(os.getenv("AI_TEMPERATURE_DEFAULT"))
    
    if os.getenv("AI_MAX_TOKENS_DEFAULT"):
        config.max_tokens_default = int(os.getenv("AI_MAX_TOKENS_DEFAULT"))
    
    if os.getenv("AI_RATE_LIMIT_PER_MINUTE"):
        config.rate_limit_per_minute = int(os.getenv("AI_RATE_LIMIT_PER_MINUTE"))
    
    if os.getenv("AI_CACHE_ENABLED"):
        config.cache_enabled = os.getenv("AI_CACHE_ENABLED").lower() == "true"
    
    return config
