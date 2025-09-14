"""
Enhanced AI message models for different scenarios and contexts.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum

class AIScenarioType(str, Enum):
    """Available AI scenario types."""
    UNAVAILABLE = "unavailable"
    BUSY = "busy"
    GENERAL_UPDATE = "general_update"
    ROMANTIC = "romantic"
    SUPPORTIVE = "supportive"
    PLAYFUL = "playful"

class AIMessageTone(str, Enum):
    """Available message tones."""
    CARING = "caring"
    ROMANTIC = "romantic"
    SUPPORTIVE = "supportive"
    PLAYFUL = "playful"
    ENCOURAGING = "encouraging"
    THOUGHTFUL = "thoughtful"

class AIMessageContext(BaseModel):
    """Context information for AI message generation."""
    calendar_events: Optional[List[Dict[str, Any]]] = Field(default=None, description="Current calendar events")
    user_mood: Optional[str] = Field(default=None, description="Current user mood")
    relationship_status: Optional[str] = Field(default=None, description="Current relationship status")
    time_of_day: Optional[str] = Field(default=None, description="Time of day context")
    previous_messages: Optional[List[Dict[str, Any]]] = Field(default=None, description="Recent message history")
    relationship_duration: Optional[str] = Field(default=None, description="How long the relationship has been")
    recent_topics: Optional[List[str]] = Field(default=None, description="Recent conversation topics")
    special_occasions: Optional[List[str]] = Field(default=None, description="Upcoming special occasions")
    partner_mood: Optional[str] = Field(default=None, description="Partner's current mood")
    is_anniversary: Optional[bool] = Field(default=False, description="Is it an anniversary")
    planning_date: Optional[bool] = Field(default=False, description="Planning a date")
    partner_stressed: Optional[bool] = Field(default=False, description="Partner is stressed")
    difficult_times: Optional[bool] = Field(default=False, description="Going through difficult times")
    suggest_game: Optional[bool] = Field(default=False, description="Suggest a game")
    fun_activity: Optional[bool] = Field(default=False, description="Suggest fun activity")

class AIScenarioRequest(BaseModel):
    """Request for AI scenario-based message generation."""
    scenario: AIScenarioType = Field(..., description="Type of scenario for message generation")
    context: AIMessageContext = Field(default_factory=AIMessageContext, description="Context information")
    tone: AIMessageTone = Field(default=AIMessageTone.CARING, description="Desired message tone")
    personalization: Optional[Dict[str, Any]] = Field(default=None, description="Additional personalization options")
    custom_instructions: Optional[str] = Field(default=None, description="Custom instructions for generation")

class AIMessageGenerationRequest(BaseModel):
    """Request for AI message generation."""
    sender_id: str = Field(..., min_length=1, description="ID of the message sender")
    receiver_id: str = Field(..., min_length=1, description="ID of the message receiver")
    scenario: AIScenarioType = Field(..., description="Scenario type for message generation")
    context: AIMessageContext = Field(default_factory=AIMessageContext, description="Context information")
    generation_options: Optional[Dict[str, Any]] = Field(default=None, description="Additional generation options")

class AIMessageResponse(BaseModel):
    """Response containing AI-generated message."""
    generated_message: str = Field(..., description="The AI-generated message content")
    confidence_score: Optional[float] = Field(default=None, description="Confidence score for the generation")
    scenario_used: AIScenarioType = Field(..., description="Scenario that was used for generation")
    context_applied: AIMessageContext = Field(..., description="Context that was applied")
    alternative_suggestions: Optional[List[str]] = Field(default=None, description="Alternative message suggestions")
    generation_metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional generation metadata")

class AITestRequest(BaseModel):
    """Request for testing AI message generation."""
    scenarios: List[AIScenarioType] = Field(..., description="Scenarios to test")
    context: AIMessageContext = Field(default_factory=AIMessageContext, description="Context for testing")
    test_options: Optional[Dict[str, Any]] = Field(default=None, description="Additional test options")
    compare_services: Optional[bool] = Field(default=False, description="Compare OpenAI vs free AI service")

class AITestResponse(BaseModel):
    """Response containing multiple AI-generated options for testing."""
    test_results: Dict[str, Dict[str, Any]] = Field(..., description="Test results for each scenario")
    comparison_metrics: Optional[Dict[str, Any]] = Field(default=None, description="Comparison metrics if requested")
    recommendations: Optional[List[str]] = Field(default=None, description="Recommendations based on test results")
    test_metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional test metadata")

class AIUnavailableRequest(BaseModel):
    """Request for generating unavailable response."""
    user_id: str = Field(..., min_length=1, description="ID of the unavailable user")
    context: AIMessageContext = Field(default_factory=AIMessageContext, description="Context information")
    auto_send: Optional[bool] = Field(default=False, description="Whether to automatically send the response")

class AIBusyRequest(BaseModel):
    """Request for generating busy response."""
    user_id: str = Field(..., min_length=1, description="ID of the busy user")
    context: AIMessageContext = Field(default_factory=AIMessageContext, description="Context information")
    estimated_free_time: Optional[str] = Field(default=None, description="Estimated time when user will be free")

class AIStatusUpdateRequest(BaseModel):
    """Request for generating status update with calendar integration."""
    user_id: str = Field(..., min_length=1, description="ID of the user")
    include_calendar: Optional[bool] = Field(default=True, description="Whether to include calendar events")
    include_mood: Optional[bool] = Field(default=True, description="Whether to include mood information")
    custom_context: Optional[str] = Field(default=None, description="Custom context to include")

class AIPromptTemplateRequest(BaseModel):
    """Request for getting prompt templates."""
    scenario: Optional[AIScenarioType] = Field(default=None, description="Specific scenario to get template for")
    include_context: Optional[bool] = Field(default=True, description="Whether to include context information")
    format_type: Optional[str] = Field(default="full", description="Format type: full, system, or scenario")

class AIPromptTemplateResponse(BaseModel):
    """Response containing prompt template information."""
    templates: Dict[str, Any] = Field(..., description="Available prompt templates")
    scenario_descriptions: Dict[str, str] = Field(..., description="Descriptions of each scenario")
    context_variables: List[str] = Field(..., description="Available context variables")
    template_metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional template metadata")

class AIUsageStats(BaseModel):
    """AI usage statistics."""
    total_generations: int = Field(default=0, description="Total number of AI generations")
    scenario_usage: Dict[str, int] = Field(default_factory=dict, description="Usage count per scenario")
    average_confidence: float = Field(default=0.0, description="Average confidence score")
    last_used: Optional[datetime] = Field(default=None, description="Last time AI was used")
    user_preferences: Optional[Dict[str, Any]] = Field(default=None, description="User's AI preferences")

class AIQualityMetrics(BaseModel):
    """Quality metrics for AI message generation."""
    appropriateness_score: float = Field(..., description="Score for message appropriateness")
    tone_consistency: float = Field(..., description="Score for tone consistency")
    context_relevance: float = Field(..., description="Score for context relevance")
    creativity_score: float = Field(..., description="Score for message creativity")
    overall_quality: float = Field(..., description="Overall quality score")
    improvement_suggestions: Optional[List[str]] = Field(default=None, description="Suggestions for improvement")
