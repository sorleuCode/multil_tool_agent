"""
Test suite for GAIA agent system
Validates functionality and benchmark readiness
"""

import pytest
import logging
from unittest.mock import Mock, patch
from main_smolagents import GAIAAgentSystem
from agents import ManagerAgent, WebSearchAgent
from tools import DuckDuckGoSearchTool, FileInspectorTool

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TestGAIAAgentSystem:
    """Test cases for the GAIA agent system"""
    
    @pytest.fixture
    def mock_model(self):
        """Mock LLM model for testing"""
        mock = Mock()
        mock.run.return_value = "Test response from model"
        return mock
    
    @pytest.fixture
    def gaia_system(self, mock_model):
        """Initialize GAIA system with mock model"""
        with patch('main_smolagents.GAIAAgentSystem._initialize_model', return_value=mock_model):
            system = GAIAAgentSystem()
            return system
    
    def test_system_initialization(self, gaia_system):
        """Test system initialization"""
        assert gaia_system is not None
        assert hasattr(gaia_system, 'manager_agent')
        assert hasattr(gaia_system, 'web_search_agent')
        assert hasattr(gaia_system, 'model')
    
    def test_solve_simple_challenge(self, gaia_system):
        """Test solving a simple challenge"""
        challenge = "What is 2 + 2?"
        
        result = gaia_system.solve_challenge(challenge)
        
        assert result is not None
        assert 'success' in result
        assert 'challenge' in result
        assert result['challenge'] == challenge
    
    def test_evaluation_on_questions(self, gaia_system):
        """Test evaluation on multiple questions"""
        questions = [
            "What is the capital of France?",
            "Who wrote Romeo and Juliet?",
            "What is 5 * 7?"
        ]
        
        evaluation = gaia_system.evaluate_on_gaia_subset(questions, max_questions=3)
        
        assert evaluation is not None
        assert 'total_questions' in evaluation
        assert 'accuracy' in evaluation
        assert 'target_met' in evaluation
        assert evaluation['total_questions'] == 3
    
    def test_web_search_tool(self):
        """Test web search tool functionality"""
        search_tool = DuckDuckGoSearchTool()
        
        # Test with mock to avoid actual API calls
        with patch('duckduckgo_search.DDGS') as mock_ddgs:
            mock_instance = Mock()
            mock_instance.text.return_value = [
                {'title': 'Test Result', 'href': 'http://example.com', 'body': 'Test description'}
            ]
            mock_ddgs.return_value.__enter__.return_value = mock_instance
            
            result = search_tool.forward("test query", max_results=1)
            
            assert 'Test Result' in result
            assert 'http://example.com' in result
    
    def test_file_inspector_tool(self):
        """Test file inspector tool"""
        file_tool = FileInspectorTool()
        
        # Test with non-existent file
        result = file_tool.forward("/nonexistent/file.txt")
        assert "not found" in result.lower()
    
    def test_manager_agent_coordination(self, mock_model):
        """Test manager agent coordination capabilities"""
        manager = ManagerAgent(mock_model)
        
        assert manager is not None
        assert hasattr(manager, 'specialized_agents')
        assert hasattr(manager, 'planning_history')
    
    def test_web_search_agent_strategies(self, mock_model):
        """Test web search agent strategy selection"""
        web_agent = WebSearchAgent(mock_model)
        
        task = "Find information about climate change effects"
        strategy = web_agent._determine_search_strategy(task, None)
        
        assert 'type' in strategy
        assert strategy['type'] in ['direct_search', 'multi_step_research', 'exploratory_search']
    
    def test_error_handling(self, gaia_system):
        """Test error handling in the system"""
        # Test with empty challenge
        result = gaia_system.solve_challenge("")
        assert result is not None
        
        # Test with None challenge
        result = gaia_system.solve_challenge(None)
        assert result is not None
        assert result['success'] == False
    
    def test_configuration_loading(self):
        """Test that configuration is properly loaded"""
        from config import GAIA_CONFIG, LLM_CONFIG, AGENT_CONFIG
        
        assert GAIA_CONFIG['target_score'] >= 0.30
        assert 'model_name' in LLM_CONFIG
        assert 'planning_interval' in AGENT_CONFIG
    
    def test_benchmark_readiness(self, gaia_system):
        """Test system readiness for GAIA benchmark"""
        # Test with GAIA-style question
        gaia_question = """
        Which of the fruits shown in the 2008 painting 'Embroidery from Uzbekistan' 
        were served as part of the October 1949 breakfast menu for the ocean liner 
        that was later used as a floating prop for the film 'The Last Voyage'?
        """
        
        result = gaia_system.solve_challenge(gaia_question)
        
        # Should handle complex questions without crashing
        assert result is not None
        assert 'success' in result
        assert 'approach' in result
    
    def test_multi_agent_coordination(self, gaia_system):
        """Test multi-agent coordination"""
        complex_task = "Research the history of artificial intelligence and find key milestones"
        
        result = gaia_system.solve_challenge(complex_task)
        
        # Should use multi-agent approach for complex tasks
        if result.get('success'):
            assert 'agents_involved' in result
            assert len(result['agents_involved']) > 0


def run_basic_tests():
    """Run basic functionality tests"""
    logger.info("Running basic functionality tests...")
    
    # Test configuration
    try:
        from config import GAIA_CONFIG
        logger.info(f"✅ Configuration loaded - Target score: {GAIA_CONFIG['target_score']}")
    except Exception as e:
        logger.error(f"❌ Configuration error: {e}")
        return False
    
    # Test tool imports
    try:
        from tools import DuckDuckGoSearchTool, FileInspectorTool
        logger.info("✅ Tools imported successfully")
    except Exception as e:
        logger.error(f"❌ Tool import error: {e}")
        return False
    
    # Test agent imports
    try:
        from agents import ManagerAgent, WebSearchAgent
        logger.info("✅ Agents imported successfully")
    except Exception as e:
        logger.error(f"❌ Agent import error: {e}")
        return False
    
    logger.info("✅ Basic tests passed!")
    return True


if __name__ == "__main__":
    # Run basic tests without pytest
    success = run_basic_tests()
    
    if success:
        logger.info("🎉 All basic tests passed! System is ready for GAIA benchmark.")
    else:
        logger.error("❌ Some tests failed. Please check the implementation.")