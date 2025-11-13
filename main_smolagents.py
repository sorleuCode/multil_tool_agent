"""
Main entry point for Hugging Face Agent Course final project
Using smolagents framework for GAIA benchmark
"""

import os
import logging
from typing import Dict, Any, Optional
from openai import OpenAI
from smolagents import OpenAIServerModel

# Import our custom components
from agents import ManagerAgent, WebSearchAgent, FileAnalysisAgent
from tools import (
    DuckDuckGoSearchTool,
    WebBrowserTool,
    FileInspectorTool,
    ImageAnalyzerTool,
)
from config import LLM_CONFIG, AGENT_CONFIG, GAIA_CONFIG

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class GAIAAgentSystem:
    """
    Complete agent system for GAIA benchmark challenges
    Based on Hugging Face's winning strategy using smolagents
    """
    
    def __init__(self):
        """
        Initialize the complete agent system
        """
        logger.info("Initializing GAIA Agent System")
        
        # Initialize LLM
        self.model = self._initialize_model()
        
        # Initialize specialized agents
        self.web_search_agent = WebSearchAgent(self.model)
        
        # Initialize manager agent with coordination capabilities
        self.manager_agent = ManagerAgent(self.model, {
            "WebSearchAgent": self.web_search_agent,
        })
        
        logger.info("GAIA Agent System initialized successfully")
    
    def _initialize_model(self) -> OpenAIServerModel:
        """
        Initialize the LLM model for agents
        """
        try:
            client = OpenAI(api_key=LLM_CONFIG["api_key"])
            
            model = OpenAIServerModel(
                model_id=LLM_CONFIG["model_name"],
                api_key=LLM_CONFIG["api_key"],
                temperature=LLM_CONFIG["temperature"],
                max_tokens=LLM_CONFIG["max_tokens"],
            )
            
            logger.info(f"Initialized model: {LLM_CONFIG['model_name']}")
            return model
            
        except Exception as e:
            logger.error(f"Failed to initialize model: {str(e)}")
            raise
    
    def solve_challenge(self, challenge: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Solve a GAIA benchmark challenge using multi-agent coordination
        
        Args:
            challenge: The challenge/question to solve
            context: Optional context information
            
        Returns:
            Comprehensive solution results
        """
        logger.info(f"Solving challenge: {challenge[:100]}...")
        
        try:
            # Use manager agent for comprehensive coordination
            result = self.manager_agent.process_task(challenge, context)
            
            # Add metadata
            result["challenge"] = challenge
            result["model_used"] = LLM_CONFIG["model_name"]
            result["system"] = "GAIA Agent System (smolagents-based)"
            
            logger.info(f"Challenge solved with success: {result.get('success', False)}")
            return result
            
        except Exception as e:
            logger.error(f"Error solving challenge: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "challenge": challenge,
            }
    
    def evaluate_on_gaia_subset(self, questions: list, max_questions: int = 10) -> Dict[str, Any]:
        """
        Evaluate system performance on GAIA question subset
        
        Args:
            questions: List of GAIA questions
            max_questions: Maximum questions to evaluate
            
        Returns:
            Evaluation results and statistics
        """
        logger.info(f"Evaluating on {min(max_questions, len(questions))} GAIA questions")
        
        results = []
        correct_count = 0
        
        for i, question in enumerate(questions[:max_questions]):
            logger.info(f"Evaluating question {i+1}: {question[:100]}...")
            
            try:
                result = self.solve_challenge(question)
                results.append(result)
                
                # Simple correctness check (in practice, you'd have ground truth answers)
                if result.get("success", False) and "error" not in result:
                    correct_count += 1
                    
            except Exception as e:
                logger.error(f"Error on question {i+1}: {str(e)}")
                results.append({
                    "success": False,
                    "error": str(e),
                    "challenge": question,
                })
        
        # Calculate statistics
        total_questions = len(results)
        accuracy = correct_count / total_questions if total_questions > 0 else 0
        
        evaluation_results = {
            "total_questions": total_questions,
            "correct_answers": correct_count,
            "accuracy": accuracy,
            "target_accuracy": GAIA_CONFIG["target_score"],
            "target_met": accuracy >= GAIA_CONFIG["target_score"],
            "individual_results": results,
            "system_info": {
                "model": LLM_CONFIG["model_name"],
                "framework": "smolagents",
                "agent_count": 2,
            }
        }
        
        logger.info(f"Evaluation complete: {accuracy:.1%} accuracy ({correct_count}/{total_questions})")
        logger.info(f"Target met: {evaluation_results['target_met']} (target: {GAIA_CONFIG['target_score']:.0%})")
        
        return evaluation_results


def main():
    """
    Main function to demonstrate the GAIA agent system
    """
    logger.info("Starting GAIA Agent System demonstration")
    
    # Initialize the system
    gaia_system = GAIAAgentSystem()
    
    # Example GAIA-style challenges
    example_challenges = [
        "What is the current stock price of Apple Inc. and how has it changed over the past month?",
        "Find the main ingredients in traditional Japanese miso soup and their nutritional benefits.",
        "Who won the Nobel Prize in Physics in 2023 and what was their discovery?",
    ]
    
    logger.info("Solving example challenges...")
    
    for i, challenge in enumerate(example_challenges, 1):
        print(f"\n{'='*60}")
        print(f"Challenge {i}: {challenge}")
        print('='*60)
        
        try:
            result = gaia_system.solve_challenge(challenge)
            
            if result.get("success", False):
                print(f"✅ Solution found!")
                print(f"Result: {result.get('final_result', 'No specific result')}")
                print(f"Approach: {result.get('approach', 'Unknown')}")
                print(f"Agents involved: {result.get('agents_involved', [])}")
            else:
                print(f"❌ Failed to solve")
                print(f"Error: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ System error: {str(e)}")
    
    # Demonstrate evaluation
    print(f"\n{'='*60}")
    print("EVALUATION ON EXAMPLE QUESTIONS")
    print('='*60)
    
    evaluation = gaia_system.evaluate_on_gaia_subset(example_challenges)
    print(f"Accuracy: {evaluation['accuracy']:.1%}")
    print(f"Target: {evaluation['target_accuracy']:.0%}")
    print(f"Target met: {evaluation['target_met']}")
    
    logger.info("Demonstration complete")


if __name__ == "__main__":
    main()