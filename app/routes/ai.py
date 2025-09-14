"""
Comprehensive AI-powered features route for the Long Love app.

This module provides advanced AI-powered features including message generation,
scenario-based responses, testing capabilities, and prompt template management.
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import time

from app.services.openai_service import openai_service
from app.services.free_ai_service import free_ai_service
from app.services.ai_context_service import AIContextService
from app.services.ai_testing_service import AITestingService
from app.services.prompt_template_manager import PromptTemplateManager
from app.routes.auth import get_current_user
from app.models.ai_message import (
    AIMessageGenerationRequest, AIMessageResponse, AITestRequest, AITestResponse,
    AIUnavailableRequest, AIBusyRequest, AIStatusUpdateRequest, AIPromptTemplateRequest,
    AIPromptTemplateResponse, AIScenarioType, AIMessageContext
)
from app.utils.ai_message_utils import AIMessageUtils

router = APIRouter()

# Initialize services
ai_context_service = AIContextService()
ai_testing_service = AITestingService()
prompt_manager = PromptTemplateManager()
ai_utils = AIMessageUtils()

# Legacy models for backward compatibility
class AIMessageRequest(BaseModel):
    """Request model for AI message generation."""
    context: Optional[str] = None
    mood: Optional[str] = None
    message_type: Optional[str] = "general"

class AIMessageResponseLegacy(BaseModel):
    """Response model for AI message generation."""
    message: str
    suggestions: List[str]

# Authentication dependency is imported from auth.py

@router.post("/ai/generate-message", response_model=AIMessageResponse)
async def generate_message(request: AIMessageGenerationRequest, 
                          current_user = Depends(get_current_user)):
    """
    Generate context-aware AI messages using sophisticated prompt templates.
    """
    try:
        start_time = time.time()
        
        # Gather context if not provided
        if not request.context.calendar_events:
            context_data = ai_context_service.gather_user_context(request.sender_id)
            request.context.calendar_events = context_data.get('calendar_events', [])
        
        # Generate message using OpenAI service
        prompt = prompt_manager.get_scenario_prompt(request.scenario.value, request.context.dict())
        generated_message = openai_service.generate_contextual_message(prompt, request.context.dict())
        
        generation_time = time.time() - start_time
        
        # Validate and sanitize message
        validation_result = ai_utils.validate_message_content(generated_message)
        if not validation_result['is_valid']:
            # Use fallback message if validation fails
            generated_message = "I'm thinking of you! How was your day?"
        
        sanitized_message = ai_utils.sanitize_ai_output(generated_message)
        
        # Generate alternative suggestions
        alternative_suggestions = ai_context_service.suggest_conversation_topics(request.sender_id)
        
        # Generate metadata
        metadata = ai_utils.generate_message_metadata(
            sanitized_message, request.context, request.scenario
        )
        
        # Track usage
        usage_record = ai_utils.track_ai_usage(
            request.sender_id, request.scenario, generation_time, True
        )
        
        return AIMessageResponse(
            generated_message=sanitized_message,
            confidence_score=0.8,  # Could be calculated based on validation
            scenario_used=request.scenario,
            context_applied=request.context,
            alternative_suggestions=alternative_suggestions[:3],
            generation_metadata=metadata
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate AI message: {str(e)}")

@router.post("/ai/generate-unavailable-response", response_model=AIMessageResponse)
async def generate_unavailable_response(request: AIUnavailableRequest,
                                      current_user: str = Depends(get_current_user)):
    """
    Generate automated responses when user is unavailable based on calendar events.
    """
    try:
        start_time = time.time()
        
        # Detect user status
        user_status = ai_context_service.detect_user_status(request.user_id)
        
        # Gather context
        context_data = ai_context_service.gather_user_context(request.user_id)
        context = AIMessageContext(**context_data)
        
        # Generate unavailable response
        generated_message = openai_service.generate_unavailable_response(context.dict())
        
        generation_time = time.time() - start_time
        
        # Validate message
        sanitized_message = ai_utils.sanitize_ai_output(generated_message)
        
        return AIMessageResponse(
            generated_message=sanitized_message,
            confidence_score=0.9,
            scenario_used=AIScenarioType.UNAVAILABLE,
            context_applied=context,
            alternative_suggestions=["I'll get back to you soon", "Currently busy, talk later"],
            generation_metadata={
                'user_status': user_status,
                'generation_time': generation_time,
                'auto_send': request.auto_send
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate unavailable response: {str(e)}")

@router.post("/ai/generate-busy-response", response_model=AIMessageResponse)
async def generate_busy_response(request: AIBusyRequest,
                               current_user: str = Depends(get_current_user)):
    """
    Generate responses when user is busy.
    """
    try:
        start_time = time.time()
        
        # Gather context
        context_data = ai_context_service.gather_user_context(request.user_id)
        context = AIMessageContext(**context_data)
        
        # Generate busy response
        generated_message = openai_service.generate_busy_response(context.dict())
        
        generation_time = time.time() - start_time
        
        # Validate and format message
        sanitized_message = ai_utils.sanitize_ai_output(generated_message)
        
        # Add estimated free time if provided
        if request.estimated_free_time:
            sanitized_message += f" I should be free around {request.estimated_free_time}."
        
        return AIMessageResponse(
            generated_message=sanitized_message,
            confidence_score=0.85,
            scenario_used=AIScenarioType.BUSY,
            context_applied=context,
            alternative_suggestions=["Busy but thinking of you", "Will respond when I can"],
            generation_metadata={
                'generation_time': generation_time,
                'estimated_free_time': request.estimated_free_time
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate busy response: {str(e)}")

@router.post("/ai/generate-status-update", response_model=AIMessageResponse)
async def generate_status_update(request: AIStatusUpdateRequest,
                               current_user: str = Depends(get_current_user)):
    """
    Generate status updates with calendar integration.
    """
    try:
        start_time = time.time()
        
        # Get calendar events if requested
        events = []
        if request.include_calendar:
            from app.services.calendar_service import calendar_service
            events = calendar_service.get_upcoming_events(days_ahead=1)
        
        # Get recent messages for context
        recent_messages = ai_context_service.get_conversation_history(request.user_id, "partner_id")
        
        # Generate status update
        generated_message = openai_service.generate_status_update_with_calendar(
            request.user_id, events, recent_messages
        )
        
        generation_time = time.time() - start_time
        
        # Validate message
        sanitized_message = ai_utils.sanitize_ai_output(generated_message)
        
        # Build context
        context = AIMessageContext(
            calendar_events=events,
            time_of_day=ai_context_service._get_time_context(),
            previous_messages=recent_messages
        )
        
        return AIMessageResponse(
            generated_message=sanitized_message,
            confidence_score=0.8,
            scenario_used=AIScenarioType.GENERAL_UPDATE,
            context_applied=context,
            alternative_suggestions=["How's your day going?", "What are you up to?"],
            generation_metadata={
                'generation_time': generation_time,
                'calendar_included': request.include_calendar,
                'mood_included': request.include_mood
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate status update: {str(e)}")

@router.get("/ai/scenarios")
async def get_available_scenarios():
    """
    Get list of available AI scenarios and their descriptions.
    """
    scenarios = {}
    for scenario in AIScenarioType:
        scenarios[scenario.value] = prompt_manager.get_scenario_description(scenario.value)
    
    return {
        "scenarios": scenarios,
        "total_count": len(scenarios),
        "descriptions": {
            "unavailable": "Generate responses when user is unavailable (meetings, sleeping, busy)",
            "busy": "Generate responses when user is busy (work, studying, traveling)",
            "general_update": "Generate general status updates and check-ins",
            "romantic": "Generate romantic messages (anniversary, date planning, missing partner)",
            "supportive": "Generate supportive messages (stress, difficult times, encouragement)",
            "playful": "Generate playful messages (jokes, games, fun activities)"
        }
    }

@router.post("/ai/test-generation", response_model=AITestResponse)
async def test_generation(request: AITestRequest,
                        current_user: str = Depends(get_current_user)):
    """
    Test different AI generation scenarios with multiple response options.
    """
    try:
        start_time = time.time()
        
        # Run comprehensive tests
        test_results = {}
        
        for scenario in request.scenarios:
            scenario_result = ai_testing_service.test_scenario_generation(
                scenario, request.context, variations=3
            )
            test_results[scenario.value] = scenario_result
        
        # Compare services if requested
        comparison_metrics = None
        if request.compare_services:
            comparison_metrics = {
                "openai_vs_free": "Comparison not implemented yet",
                "performance_difference": "Analysis pending"
            }
        
        # Generate recommendations
        recommendations = []
        if test_results:
            best_scenario = max(test_results.keys(), 
                              key=lambda s: test_results[s].get('metrics', {}).get('average_quality_score', 0))
            recommendations.append(f"Best performing scenario: {best_scenario}")
            recommendations.append("Consider using context-aware generation for better results")
        
        test_time = time.time() - start_time
        
        return AITestResponse(
            test_results=test_results,
            comparison_metrics=comparison_metrics,
            recommendations=recommendations,
            test_metadata={
                'test_duration': test_time,
                'scenarios_tested': len(request.scenarios),
                'timestamp': datetime.now()
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to run AI tests: {str(e)}")

@router.get("/ai/prompt-templates")
async def get_prompt_templates(request: AIPromptTemplateRequest = Depends()):
    """
    View available prompt templates for debugging and analysis.
    """
    try:
        templates = {}
        scenario_descriptions = {}
        context_variables = [
            'calendar_events', 'user_mood', 'relationship_status', 'time_of_day',
            'previous_messages', 'relationship_duration', 'recent_topics',
            'special_occasions', 'partner_mood', 'is_anniversary', 'planning_date',
            'partner_stressed', 'difficult_times', 'suggest_game', 'fun_activity'
        ]
        
        if request.scenario:
            # Get specific scenario template
            templates[request.scenario.value] = prompt_manager.get_scenario_prompt(
                request.scenario.value, {}
            )
            scenario_descriptions[request.scenario.value] = prompt_manager.get_scenario_description(
                request.scenario.value
            )
        else:
            # Get all templates
            for scenario in AIScenarioType:
                templates[scenario.value] = prompt_manager.get_scenario_prompt(scenario.value, {})
                scenario_descriptions[scenario.value] = prompt_manager.get_scenario_description(scenario.value)
        
        return AIPromptTemplateResponse(
            templates=templates,
            scenario_descriptions=scenario_descriptions,
            context_variables=context_variables,
            template_metadata={
                'format_type': request.format_type,
                'include_context': request.include_context,
                'total_templates': len(templates)
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get prompt templates: {str(e)}")

@router.post("/ai/message", response_model=AIMessageResponseLegacy)
async def generate_message_legacy(request: AIMessageRequest):
    """
    Legacy endpoint for AI message generation (backward compatibility).
    """
    try:
        # Use the free AI service to generate a message
        ai_content = free_ai_service.generate_message(
            request.context or "Thinking of you", 
            request.mood or "caring"
        )
        
        # Generate some suggestions
        suggestions = [
            "Thinking of you always",
            "You make my day brighter", 
            "Distance means nothing when you mean everything",
            f"Hope your {request.context or 'day'} is going well!"
        ]
        
        return AIMessageResponseLegacy(
            message=ai_content,
            suggestions=suggestions
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate AI message: {str(e)}")

@router.get("/ai/conversation-starters")
async def get_conversation_starters():
    """
    Get AI-generated conversation starters for couples.
    """
    return {
        "starters": [
            "What's the best part of your day so far?",
            "If you could travel anywhere right now, where would we go?",
            "What's something new you learned today?",
            "What's your favorite memory of us together?",
            "What are you most excited about this week?"
        ]
    }

@router.get("/ai/relationship-tips")
async def get_relationship_tips():
    """
    Get AI-powered relationship tips for long-distance couples.
    """
    return {
        "tips": [
            "Schedule regular video calls to maintain connection",
            "Send surprise messages throughout the day",
            "Plan virtual dates like watching movies together",
            "Share photos of your daily activities",
            "Set goals for your next visit together"
        ]
    }

@router.get("/ai/usage-stats")
async def get_usage_stats(current_user: str = Depends(get_current_user)):
    """
    Get AI usage statistics for the current user.
    """
    # This would integrate with actual usage tracking
    return {
        "total_generations": 0,
        "scenario_usage": {},
        "average_confidence": 0.0,
        "last_used": None,
        "user_preferences": {}
    }

@router.post("/ai/validate-message")
async def validate_message(message: str, scenario: AIScenarioType):
    """
    Validate an AI-generated message for quality and appropriateness.
    """
    try:
        validation_result = ai_utils.validate_message_content(message)
        sentiment = ai_utils.calculate_message_sentiment(message)
        topics = ai_utils.extract_key_topics(message)
        
        return {
            "validation": validation_result,
            "sentiment": sentiment,
            "topics": topics,
            "optimized_message": ai_utils.optimize_message_for_scenario(message, scenario)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to validate message: {str(e)}")

@router.get("/ai/health")
async def ai_health_check():
    """
    Health check for AI services.
    """
    try:
        # Test OpenAI service
        openai_status = "healthy"
        try:
            test_message = openai_service.generate_message("test", "caring")
            if "API key not configured" in test_message:
                openai_status = "configured_but_no_key"
        except Exception:
            openai_status = "unhealthy"
        
        # Test prompt manager
        prompt_status = "healthy"
        try:
            prompt_manager.get_scenario_prompt("general_update", {})
        except Exception:
            prompt_status = "unhealthy"
        
        # Test context service
        context_status = "healthy"
        try:
            ai_context_service.gather_user_context("test_user")
        except Exception:
            context_status = "unhealthy"
        
        return {
            "status": "healthy" if all(s == "healthy" for s in [openai_status, prompt_status, context_status]) else "degraded",
            "services": {
                "openai": openai_status,
                "prompt_manager": prompt_status,
                "context_service": context_status
            },
            "timestamp": datetime.now()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI health check failed: {str(e)}")
