"""
AI testing and evaluation service for testing different scenarios and prompt effectiveness.
"""

from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import time
import json
from app.services.openai_service import openai_service
from app.services.free_ai_service import free_ai_service
from app.services.prompt_template_manager import PromptTemplateManager
from app.models.ai_message import AIScenarioType, AIMessageContext, AIQualityMetrics

class AITestingService:
    def __init__(self):
        self.openai_service = openai_service
        self.free_ai_service = free_ai_service
        self.prompt_manager = PromptTemplateManager()
        self.test_results = {}
        self.benchmark_data = {}
    
    def test_scenario_generation(self, scenario: AIScenarioType, context: AIMessageContext, 
                               variations: int = 3) -> Dict[str, Any]:
        """Test generation for a specific scenario with multiple variations."""
        test_results = {
            'scenario': scenario,
            'context': context.dict(),
            'variations': [],
            'metrics': {},
            'timestamp': datetime.now()
        }
        
        for i in range(variations):
            start_time = time.time()
            
            try:
                # Generate using OpenAI service
                prompt = self.prompt_manager.get_scenario_prompt(scenario.value, context.dict())
                message = self.openai_service.generate_contextual_message(prompt, context.dict())
                
                generation_time = time.time() - start_time
                
                variation_result = {
                    'variation_id': i + 1,
                    'message': message,
                    'generation_time': generation_time,
                    'service': 'openai',
                    'success': True,
                    'error': None
                }
                
                # Evaluate message quality
                quality_metrics = self.evaluate_message_quality(message, scenario, context)
                variation_result['quality_metrics'] = quality_metrics.dict()
                
            except Exception as e:
                variation_result = {
                    'variation_id': i + 1,
                    'message': None,
                    'generation_time': time.time() - start_time,
                    'service': 'openai',
                    'success': False,
                    'error': str(e),
                    'quality_metrics': None
                }
            
            test_results['variations'].append(variation_result)
        
        # Calculate overall metrics
        successful_variations = [v for v in test_results['variations'] if v['success']]
        if successful_variations:
            test_results['metrics'] = {
                'success_rate': len(successful_variations) / len(test_results['variations']),
                'average_generation_time': sum(v['generation_time'] for v in successful_variations) / len(successful_variations),
                'average_quality_score': sum(v['quality_metrics']['overall_quality'] for v in successful_variations if v['quality_metrics']) / len(successful_variations),
                'best_variation': max(successful_variations, key=lambda v: v['quality_metrics']['overall_quality'] if v['quality_metrics'] else 0)
            }
        
        return test_results
    
    def compare_prompt_variations(self, scenario: AIScenarioType, context: AIMessageContext) -> Dict[str, Any]:
        """Compare different prompt variations for the same scenario."""
        comparison_results = {
            'scenario': scenario,
            'context': context.dict(),
            'prompt_variations': [],
            'comparison_metrics': {},
            'timestamp': datetime.now()
        }
        
        # Get different prompt variations
        variations = self._get_prompt_variations(scenario, context)
        
        for i, prompt in enumerate(variations):
            start_time = time.time()
            
            try:
                message = self.openai_service.generate_contextual_message(prompt, context.dict())
                generation_time = time.time() - start_time
                
                variation_result = {
                    'variation_id': i + 1,
                    'prompt': prompt,
                    'message': message,
                    'generation_time': generation_time,
                    'success': True,
                    'error': None
                }
                
                # Evaluate message quality
                quality_metrics = self.evaluate_message_quality(message, scenario, context)
                variation_result['quality_metrics'] = quality_metrics.dict()
                
            except Exception as e:
                variation_result = {
                    'variation_id': i + 1,
                    'prompt': prompt,
                    'message': None,
                    'generation_time': time.time() - start_time,
                    'success': False,
                    'error': str(e),
                    'quality_metrics': None
                }
            
            comparison_results['prompt_variations'].append(variation_result)
        
        # Calculate comparison metrics
        successful_variations = [v for v in comparison_results['prompt_variations'] if v['success']]
        if successful_variations:
            comparison_results['comparison_metrics'] = {
                'best_prompt': max(successful_variations, key=lambda v: v['quality_metrics']['overall_quality'] if v['quality_metrics'] else 0),
                'fastest_prompt': min(successful_variations, key=lambda v: v['generation_time']),
                'most_consistent': self._find_most_consistent_variation(successful_variations),
                'average_quality_by_prompt': {v['variation_id']: v['quality_metrics']['overall_quality'] for v in successful_variations if v['quality_metrics']}
            }
        
        return comparison_results
    
    def evaluate_message_quality(self, message: str, scenario: AIScenarioType, 
                               context: AIMessageContext) -> AIQualityMetrics:
        """Evaluate the quality of a generated message."""
        if not message:
            return AIQualityMetrics(
                appropriateness_score=0.0,
                tone_consistency=0.0,
                context_relevance=0.0,
                creativity_score=0.0,
                overall_quality=0.0,
                improvement_suggestions=["Message is empty or invalid"]
            )
        
        # Evaluate appropriateness
        appropriateness_score = self._evaluate_appropriateness(message, scenario)
        
        # Evaluate tone consistency
        tone_consistency = self._evaluate_tone_consistency(message, scenario)
        
        # Evaluate context relevance
        context_relevance = self._evaluate_context_relevance(message, context)
        
        # Evaluate creativity
        creativity_score = self._evaluate_creativity(message)
        
        # Calculate overall quality
        overall_quality = (appropriateness_score + tone_consistency + context_relevance + creativity_score) / 4
        
        # Generate improvement suggestions
        improvement_suggestions = self._generate_improvement_suggestions(
            message, appropriateness_score, tone_consistency, context_relevance, creativity_score
        )
        
        return AIQualityMetrics(
            appropriateness_score=appropriateness_score,
            tone_consistency=tone_consistency,
            context_relevance=context_relevance,
            creativity_score=creativity_score,
            overall_quality=overall_quality,
            improvement_suggestions=improvement_suggestions
        )
    
    def generate_test_suite(self, scenarios: List[AIScenarioType], 
                           context: AIMessageContext) -> Dict[str, Any]:
        """Generate a comprehensive test suite for multiple scenarios."""
        test_suite = {
            'scenarios_tested': scenarios,
            'context': context.dict(),
            'test_results': {},
            'overall_metrics': {},
            'timestamp': datetime.now()
        }
        
        total_tests = 0
        successful_tests = 0
        total_quality_score = 0
        
        for scenario in scenarios:
            test_result = self.test_scenario_generation(scenario, context)
            test_suite['test_results'][scenario.value] = test_result
            
            if test_result['metrics']:
                total_tests += len(test_result['variations'])
                successful_tests += len([v for v in test_result['variations'] if v['success']])
                total_quality_score += test_result['metrics']['average_quality_score']
        
        # Calculate overall metrics
        if total_tests > 0:
            test_suite['overall_metrics'] = {
                'total_tests': total_tests,
                'successful_tests': successful_tests,
                'success_rate': successful_tests / total_tests,
                'average_quality_score': total_quality_score / len(scenarios) if scenarios else 0,
                'best_scenario': self._find_best_scenario(test_suite['test_results']),
                'worst_scenario': self._find_worst_scenario(test_suite['test_results'])
            }
        
        return test_suite
    
    def run_scenario_tests(self, scenarios: List[AIScenarioType], 
                          context: AIMessageContext) -> Dict[str, Any]:
        """Run comprehensive tests for multiple scenarios."""
        return self.generate_test_suite(scenarios, context)
    
    def benchmark_response_times(self, scenario: AIScenarioType, 
                                context: AIMessageContext, iterations: int = 10) -> Dict[str, Any]:
        """Benchmark response times for a scenario."""
        benchmark_results = {
            'scenario': scenario,
            'context': context.dict(),
            'iterations': iterations,
            'response_times': [],
            'metrics': {},
            'timestamp': datetime.now()
        }
        
        response_times = []
        
        for i in range(iterations):
            start_time = time.time()
            
            try:
                prompt = self.prompt_manager.get_scenario_prompt(scenario.value, context.dict())
                message = self.openai_service.generate_contextual_message(prompt, context.dict())
                response_time = time.time() - start_time
                response_times.append(response_time)
                
                benchmark_results['response_times'].append({
                    'iteration': i + 1,
                    'response_time': response_time,
                    'success': True,
                    'message_length': len(message) if message else 0
                })
                
            except Exception as e:
                response_time = time.time() - start_time
                response_times.append(response_time)
                
                benchmark_results['response_times'].append({
                    'iteration': i + 1,
                    'response_time': response_time,
                    'success': False,
                    'error': str(e)
                })
        
        # Calculate metrics
        if response_times:
            benchmark_results['metrics'] = {
                'average_response_time': sum(response_times) / len(response_times),
                'min_response_time': min(response_times),
                'max_response_time': max(response_times),
                'median_response_time': sorted(response_times)[len(response_times) // 2],
                'success_rate': len([r for r in benchmark_results['response_times'] if r['success']]) / iterations
            }
        
        return benchmark_results
    
    def validate_prompt_templates(self) -> Dict[str, Any]:
        """Validate all prompt templates for correctness and completeness."""
        validation_results = {
            'total_templates': 0,
            'valid_templates': 0,
            'invalid_templates': 0,
            'validation_details': {},
            'timestamp': datetime.now()
        }
        
        scenarios = self.prompt_manager.get_available_scenarios()
        
        for scenario in scenarios:
            validation_results['total_templates'] += 1
            
            try:
                # Test template generation
                context = AIMessageContext()
                prompt = self.prompt_manager.get_scenario_prompt(scenario, context.dict())
                
                if prompt and len(prompt.strip()) > 0:
                    validation_results['valid_templates'] += 1
                    validation_results['validation_details'][scenario] = {
                        'status': 'valid',
                        'prompt_length': len(prompt),
                        'has_system_prompt': 'system' in prompt.lower(),
                        'has_context': 'context' in prompt.lower()
                    }
                else:
                    validation_results['invalid_templates'] += 1
                    validation_results['validation_details'][scenario] = {
                        'status': 'invalid',
                        'error': 'Empty or invalid prompt'
                    }
                    
            except Exception as e:
                validation_results['invalid_templates'] += 1
                validation_results['validation_details'][scenario] = {
                    'status': 'invalid',
                    'error': str(e)
                }
        
        return validation_results
    
    def export_test_results(self, test_results: Dict[str, Any], format_type: str = 'json') -> str:
        """Export test results in specified format."""
        if format_type == 'json':
            return json.dumps(test_results, indent=2, default=str)
        elif format_type == 'csv':
            return self._export_to_csv(test_results)
        else:
            raise ValueError(f"Unsupported format type: {format_type}")
    
    def _get_prompt_variations(self, scenario: AIScenarioType, context: AIMessageContext) -> List[str]:
        """Get different prompt variations for testing."""
        variations = []
        
        # Standard prompt
        standard_prompt = self.prompt_manager.get_scenario_prompt(scenario.value, context.dict())
        variations.append(standard_prompt)
        
        # Shorter prompt
        shorter_prompt = self.prompt_manager.build_full_prompt(scenario.value, context.dict(), "Keep it brief and concise.")
        variations.append(shorter_prompt)
        
        # Longer prompt with more context
        longer_prompt = self.prompt_manager.build_full_prompt(scenario.value, context.dict(), "Include more personal details and emotional context.")
        variations.append(longer_prompt)
        
        return variations
    
    def _evaluate_appropriateness(self, message: str, scenario: AIScenarioType) -> float:
        """Evaluate if message is appropriate for the scenario."""
        # Simple keyword-based evaluation
        message_lower = message.lower()
        
        if scenario == AIScenarioType.UNAVAILABLE:
            if any(word in message_lower for word in ['unavailable', 'busy', 'meeting', 'soon', 'later']):
                return 0.8
        elif scenario == AIScenarioType.ROMANTIC:
            if any(word in message_lower for word in ['love', 'miss', 'heart', 'together', 'special']):
                return 0.8
        elif scenario == AIScenarioType.SUPPORTIVE:
            if any(word in message_lower for word in ['support', 'here', 'care', 'understand', 'help']):
                return 0.8
        
        return 0.5  # Default score
    
    def _evaluate_tone_consistency(self, message: str, scenario: AIScenarioType) -> float:
        """Evaluate tone consistency with scenario."""
        message_lower = message.lower()
        
        # Check for appropriate tone indicators
        if scenario == AIScenarioType.PLAYFUL:
            if any(word in message_lower for word in ['fun', 'laugh', 'joke', 'game', 'play']):
                return 0.8
        elif scenario == AIScenarioType.SUPPORTIVE:
            if any(word in message_lower for word in ['support', 'care', 'here', 'together']):
                return 0.8
        
        return 0.6  # Default score
    
    def _evaluate_context_relevance(self, message: str, context: AIMessageContext) -> float:
        """Evaluate relevance to provided context."""
        if not context.calendar_events:
            return 0.5
        
        message_lower = message.lower()
        context_keywords = []
        
        for event in context.calendar_events:
            summary = event.get('summary', '').lower()
            context_keywords.extend(summary.split())
        
        # Check if message references context
        context_matches = sum(1 for keyword in context_keywords if keyword in message_lower)
        
        if context_matches > 0:
            return min(0.8, 0.4 + (context_matches * 0.1))
        
        return 0.4
    
    def _evaluate_creativity(self, message: str) -> float:
        """Evaluate message creativity."""
        # Simple creativity metrics
        creativity_score = 0.5
        
        # Check for variety in sentence structure
        sentences = message.split('.')
        if len(sentences) > 1:
            creativity_score += 0.1
        
        # Check for emotional words
        emotional_words = ['love', 'miss', 'excited', 'happy', 'wonderful', 'amazing', 'beautiful']
        if any(word in message.lower() for word in emotional_words):
            creativity_score += 0.1
        
        # Check for personalization
        personal_words = ['you', 'your', 'us', 'we', 'our']
        if any(word in message.lower() for word in personal_words):
            creativity_score += 0.1
        
        return min(1.0, creativity_score)
    
    def _generate_improvement_suggestions(self, message: str, appropriateness: float, 
                                        tone_consistency: float, context_relevance: float, 
                                        creativity: float) -> List[str]:
        """Generate improvement suggestions based on evaluation scores."""
        suggestions = []
        
        if appropriateness < 0.6:
            suggestions.append("Consider making the message more appropriate for the scenario")
        
        if tone_consistency < 0.6:
            suggestions.append("Improve tone consistency with the intended scenario")
        
        if context_relevance < 0.5:
            suggestions.append("Include more context-specific information")
        
        if creativity < 0.6:
            suggestions.append("Add more creative and personalized elements")
        
        if len(message) < 20:
            suggestions.append("Consider making the message more detailed")
        
        if len(message) > 200:
            suggestions.append("Consider making the message more concise")
        
        return suggestions
    
    def _find_most_consistent_variation(self, variations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Find the most consistent variation based on quality metrics."""
        if not variations:
            return {}
        
        # Calculate consistency score (lower variance is better)
        quality_scores = [v['quality_metrics']['overall_quality'] for v in variations if v['quality_metrics']]
        if not quality_scores:
            return variations[0]
        
        avg_quality = sum(quality_scores) / len(quality_scores)
        variances = [abs(score - avg_quality) for score in quality_scores]
        
        min_variance_index = variances.index(min(variances))
        return variations[min_variance_index]
    
    def _find_best_scenario(self, test_results: Dict[str, Any]) -> str:
        """Find the best performing scenario."""
        best_scenario = None
        best_score = 0
        
        for scenario, results in test_results.items():
            if results.get('metrics', {}).get('average_quality_score', 0) > best_score:
                best_score = results['metrics']['average_quality_score']
                best_scenario = scenario
        
        return best_scenario or "none"
    
    def _find_worst_scenario(self, test_results: Dict[str, Any]) -> str:
        """Find the worst performing scenario."""
        worst_scenario = None
        worst_score = 1.0
        
        for scenario, results in test_results.items():
            if results.get('metrics', {}).get('average_quality_score', 1.0) < worst_score:
                worst_score = results['metrics']['average_quality_score']
                worst_scenario = scenario
        
        return worst_scenario or "none"
    
    def _export_to_csv(self, test_results: Dict[str, Any]) -> str:
        """Export test results to CSV format."""
        # Simple CSV export implementation
        csv_lines = ["Scenario,Quality Score,Success Rate,Average Time"]
        
        if 'test_results' in test_results:
            for scenario, results in test_results['test_results'].items():
                metrics = results.get('metrics', {})
                csv_lines.append(f"{scenario},{metrics.get('average_quality_score', 0):.2f},{metrics.get('success_rate', 0):.2f},{metrics.get('average_generation_time', 0):.2f}")
        
        return "\n".join(csv_lines)
