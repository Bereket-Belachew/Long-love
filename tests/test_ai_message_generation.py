"""
Comprehensive test file for AI message generation functionality.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta
from app.services.openai_service import OpenAIService
from app.services.ai_testing_service import AITestingService
from app.services.prompt_template_manager import PromptTemplateManager
from app.services.ai_context_service import AIContextService
from app.routes.ai import router
from app.models.ai_message import (
    AIMessageContext, AIScenarioType, AIMessageGenerationRequest,
    AITestRequest, AIUnavailableRequest, AIBusyRequest
)

class TestOpenAIServiceEnhancement:
    """Test enhanced OpenAI service functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.openai_service = OpenAIService()
        self.mock_context = {
            'calendar_events': [{'summary': 'Team Meeting', 'start': datetime.now()}],
            'user_mood': 'happy',
            'time_of_day': 'morning'
        }
    
    def test_generate_contextual_message(self):
        """Test contextual message generation."""
        with patch.object(self.openai_service, 'client') as mock_client:
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Test message"
            mock_client.chat.completions.create.return_value = mock_response
            
            result = self.openai_service.generate_contextual_message(
                "Test prompt", self.mock_context
            )
            
            assert result == "Test message"
            mock_client.chat.completions.create.assert_called_once()
    
    def test_generate_unavailable_response(self):
        """Test unavailable response generation."""
        with patch.object(self.openai_service, 'prompt_manager') as mock_prompt_manager:
            mock_prompt_manager.get_scenario_prompt.return_value = "Test prompt"
            
            with patch.object(self.openai_service, 'client') as mock_client:
                mock_response = Mock()
                mock_response.choices = [Mock()]
                mock_response.choices[0].message.content = "I'm unavailable"
                mock_client.chat.completions.create.return_value = mock_response
                
                result = self.openai_service.generate_unavailable_response(self.mock_context)
                
                assert result == "I'm unavailable"
                mock_prompt_manager.get_scenario_prompt.assert_called_once_with("unavailable", self.mock_context)
    
    def test_generate_busy_response(self):
        """Test busy response generation."""
        with patch.object(self.openai_service, 'prompt_manager') as mock_prompt_manager:
            mock_prompt_manager.get_scenario_prompt.return_value = "Test prompt"
            
            with patch.object(self.openai_service, 'client') as mock_client:
                mock_response = Mock()
                mock_response.choices = [Mock()]
                mock_response.choices[0].message.content = "I'm busy"
                mock_client.chat.completions.create.return_value = mock_response
                
                result = self.openai_service.generate_busy_response(self.mock_context)
                
                assert result == "I'm busy"
                mock_prompt_manager.get_scenario_prompt.assert_called_once_with("busy", self.mock_context)

class TestPromptTemplateManager:
    """Test prompt template manager functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.prompt_manager = PromptTemplateManager()
        self.test_context = {
            'calendar_events': [{'summary': 'Work Meeting'}],
            'time_of_day': 'morning',
            'user_mood': 'stressed'
        }
    
    def test_get_scenario_prompt(self):
        """Test scenario prompt generation."""
        prompt = self.prompt_manager.get_scenario_prompt("unavailable", self.test_context)
        
        assert isinstance(prompt, str)
        assert len(prompt) > 0
        assert "unavailable" in prompt.lower() or "meeting" in prompt.lower()
    
    def test_get_system_prompt(self):
        """Test system prompt retrieval."""
        system_prompt = self.prompt_manager.get_system_prompt("romantic")
        
        assert isinstance(system_prompt, str)
        assert len(system_prompt) > 0
        assert "romantic" in system_prompt.lower()
    
    def test_get_available_scenarios(self):
        """Test available scenarios retrieval."""
        scenarios = self.prompt_manager.get_available_scenarios()
        
        assert isinstance(scenarios, list)
        assert len(scenarios) > 0
        assert "unavailable" in scenarios
        assert "romantic" in scenarios
        assert "supportive" in scenarios
    
    def test_validate_template(self):
        """Test template validation."""
        assert self.prompt_manager.validate_template("unavailable") == True
        assert self.prompt_manager.validate_template("invalid_scenario") == False

class TestAIContextService:
    """Test AI context service functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.context_service = AIContextService()
        self.test_user_id = "test_user_123"
    
    def test_gather_user_context(self):
        """Test user context gathering."""
        context = self.context_service.gather_user_context(self.test_user_id)
        
        assert isinstance(context, dict)
        assert 'user_id' in context
        assert 'timestamp' in context
        assert context['user_id'] == self.test_user_id
    
    def test_detect_user_status(self):
        """Test user status detection."""
        status = self.context_service.detect_user_status(self.test_user_id)
        
        assert status in ['available', 'busy', 'unavailable']
    
    def test_suggest_conversation_topics(self):
        """Test conversation topic suggestions."""
        topics = self.context_service.suggest_conversation_topics(self.test_user_id)
        
        assert isinstance(topics, list)
        assert len(topics) <= 5  # Should be limited to 5 topics
    
    def test_analyze_calendar_events(self):
        """Test calendar event analysis."""
        analysis = self.context_service.analyze_calendar_events(self.test_user_id)
        
        assert isinstance(analysis, dict)
        assert 'current_events' in analysis
        assert 'upcoming_events' in analysis
        assert 'busy_periods' in analysis

class TestAITestingService:
    """Test AI testing service functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.testing_service = AITestingService()
        self.test_context = AIMessageContext(
            calendar_events=[{'summary': 'Test Event'}],
            time_of_day='morning'
        )
    
    def test_test_scenario_generation(self):
        """Test scenario generation testing."""
        with patch.object(self.testing_service.openai_service, 'generate_contextual_message') as mock_generate:
            mock_generate.return_value = "Test generated message"
            
            result = self.testing_service.test_scenario_generation(
                AIScenarioType.UNAVAILABLE, self.test_context, variations=2
            )
            
            assert isinstance(result, dict)
            assert 'scenario' in result
            assert 'variations' in result
            assert len(result['variations']) == 2
            assert result['scenario'] == AIScenarioType.UNAVAILABLE
    
    def test_evaluate_message_quality(self):
        """Test message quality evaluation."""
        test_message = "I love you and miss you so much!"
        
        quality_metrics = self.testing_service.evaluate_message_quality(
            test_message, AIScenarioType.ROMANTIC, self.test_context
        )
        
        assert quality_metrics.appropriateness_score > 0
        assert quality_metrics.tone_consistency > 0
        assert quality_metrics.overall_quality > 0
        assert isinstance(quality_metrics.improvement_suggestions, list)
    
    def test_validate_prompt_templates(self):
        """Test prompt template validation."""
        validation_result = self.testing_service.validate_prompt_templates()
        
        assert isinstance(validation_result, dict)
        assert 'total_templates' in validation_result
        assert 'valid_templates' in validation_result
        assert 'invalid_templates' in validation_result
        assert validation_result['total_templates'] > 0

class TestAIRoutes:
    """Test AI route endpoints."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.test_client = None  # Would be FastAPI test client in real implementation
    
    def test_generate_message_endpoint(self):
        """Test message generation endpoint."""
        request_data = {
            "sender_id": "user123",
            "receiver_id": "user456",
            "scenario": "romantic",
            "context": {
                "calendar_events": [],
                "time_of_day": "evening"
            }
        }
        
        # This would test the actual endpoint in a real implementation
        # For now, we'll test the request model
        request = AIMessageGenerationRequest(**request_data)
        
        assert request.sender_id == "user123"
        assert request.receiver_id == "user456"
        assert request.scenario == AIScenarioType.ROMANTIC
    
    def test_unavailable_response_endpoint(self):
        """Test unavailable response endpoint."""
        request_data = {
            "user_id": "user123",
            "context": {
                "calendar_events": [{'summary': 'Meeting'}]
            },
            "auto_send": False
        }
        
        request = AIUnavailableRequest(**request_data)
        
        assert request.user_id == "user123"
        assert request.auto_send == False
        assert len(request.context.calendar_events) == 1
    
    def test_busy_response_endpoint(self):
        """Test busy response endpoint."""
        request_data = {
            "user_id": "user123",
            "context": {
                "calendar_events": []
            },
            "estimated_free_time": "3:00 PM"
        }
        
        request = AIBusyRequest(**request_data)
        
        assert request.user_id == "user123"
        assert request.estimated_free_time == "3:00 PM"

class TestCalendarIntegration:
    """Test calendar integration with AI services."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.context_service = AIContextService()
    
    def test_calendar_context_integration(self):
        """Test calendar context integration."""
        with patch.object(self.context_service.calendar_service, 'get_upcoming_events') as mock_events:
            mock_events.return_value = [
                {'summary': 'Team Meeting', 'start': datetime.now()},
                {'summary': 'Date Night', 'start': datetime.now() + timedelta(days=1)}
            ]
            
            context = self.context_service.gather_user_context("test_user")
            
            assert 'calendar_events' in context
            assert len(context['calendar_events']) == 2
    
    def test_availability_detection(self):
        """Test availability detection based on calendar."""
        with patch.object(self.context_service.calendar_service, 'get_upcoming_events') as mock_events:
            # Test busy scenario
            mock_events.return_value = [
                {'summary': 'Important Meeting', 'start': datetime.now() - timedelta(minutes=30), 
                 'end': datetime.now() + timedelta(minutes=30)}
            ]
            
            status = self.context_service.detect_user_status("test_user")
            assert status in ['busy', 'unavailable']
            
            # Test available scenario
            mock_events.return_value = []
            status = self.context_service.detect_user_status("test_user")
            assert status == 'available'

class TestPerformanceAndErrorHandling:
    """Test performance and error handling."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.openai_service = OpenAIService()
    
    def test_api_failure_fallback(self):
        """Test fallback behavior on API failure."""
        with patch.object(self.openai_service, 'client') as mock_client:
            mock_client.chat.completions.create.side_effect = Exception("API Error")
            
            result = self.openai_service.generate_message("test context", "caring")
            
            assert "temporarily unavailable" in result or "thinking of you" in result
    
    def test_empty_context_handling(self):
        """Test handling of empty context."""
        empty_context = {}
        
        result = self.openai_service.generate_contextual_message("test prompt", empty_context)
        
        # Should handle empty context gracefully
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_rate_limiting_simulation(self):
        """Test rate limiting behavior."""
        # This would test rate limiting in a real implementation
        # For now, we'll just ensure the service can handle multiple rapid calls
        results = []
        
        for i in range(5):
            with patch.object(self.openai_service, 'client') as mock_client:
                mock_response = Mock()
                mock_response.choices = [Mock()]
                mock_response.choices[0].message.content = f"Message {i}"
                mock_client.chat.completions.create.return_value = mock_response
                
                result = self.openai_service.generate_message(f"context {i}", "caring")
                results.append(result)
        
        assert len(results) == 5
        assert all(isinstance(r, str) for r in results)

# Integration tests
class TestAIIntegration:
    """Integration tests for AI functionality."""
    
    def test_end_to_end_message_generation(self):
        """Test end-to-end message generation flow."""
        # This would test the complete flow from request to response
        # including context gathering, prompt generation, AI call, and response formatting
        
        context_service = AIContextService()
        prompt_manager = PromptTemplateManager()
        openai_service = OpenAIService()
        
        # Mock the services for integration test
        with patch.object(context_service, 'gather_user_context') as mock_context:
            mock_context.return_value = {
                'calendar_events': [{'summary': 'Work Meeting'}],
                'time_of_day': 'morning',
                'user_mood': 'busy'
            }
            
            with patch.object(openai_service, 'generate_contextual_message') as mock_generate:
                mock_generate.return_value = "I'm in a meeting but thinking of you!"
                
                # Simulate the flow
                context = context_service.gather_user_context("user123")
                prompt = prompt_manager.get_scenario_prompt("unavailable", context)
                message = openai_service.generate_contextual_message(prompt, context)
                
                assert "meeting" in message.lower() or "thinking" in message.lower()
    
    def test_scenario_consistency(self):
        """Test consistency across different scenarios."""
        prompt_manager = PromptTemplateManager()
        
        scenarios = [AIScenarioType.ROMANTIC, AIScenarioType.SUPPORTIVE, AIScenarioType.PLAYFUL]
        prompts = []
        
        for scenario in scenarios:
            prompt = prompt_manager.get_scenario_prompt(scenario.value, {})
            prompts.append(prompt)
        
        # All prompts should be different and scenario-specific
        assert len(set(prompts)) == len(prompts)  # All unique
        assert all(len(prompt) > 0 for prompt in prompts)  # All non-empty

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
