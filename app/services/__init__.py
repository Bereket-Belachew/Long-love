# Import all service instances for easy access
from .message_service import message_service
from .openai_service import openai_service
from .free_ai_service import free_ai_service
from .calendar_service import calendar_service
from .auth_service import auth_service
from .relationship_service import relationship_service
from .prompt_template_manager import PromptTemplateManager
from .ai_context_service import AIContextService
from .ai_testing_service import AITestingService

# Initialize service instances
prompt_template_manager = PromptTemplateManager()
ai_context_service = AIContextService()
ai_testing_service = AITestingService()

__all__ = [
    "message_service",
    "openai_service", 
    "free_ai_service",
    "calendar_service",
    "auth_service",
    "relationship_service",
    "prompt_template_manager",
    "ai_context_service",
    "ai_testing_service"
]
