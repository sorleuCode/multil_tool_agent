"""
Manager Agent for coordinating multi-agent system
Based on smolagents framework and Hugging Face's winning GAIA strategy
"""

from typing import List, Dict, Any, Optional
from smolagents import CodeAgent
from .base_agent import BaseAgent
from tools import (
    DuckDuckGoSearchTool,
    WebBrowserTool,
    FileInspectorTool,
    ImageAnalyzerTool,
)
from config import MULTI_AGENT_CONFIG, AGENT_CONFIG
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ManagerAgent(BaseAgent):
    """
    Manager agent that coordinates specialized agents
    Based on Hugging Face's winning GAIA benchmark strategy
    """
    
    def __init__(self, model, specialized_agents: Optional[Dict[str, BaseAgent]] = None):
        """
        Initialize manager agent with coordination capabilities
        
        Args:
            model: LLM model for the agent
            specialized_agents: Dictionary of specialized agents to coordinate
        """
        
        # Core tools for the manager
        core_tools = [
            DuckDuckGoSearchTool(),
            WebBrowserTool(),
            FileInspectorTool(),
            ImageAnalyzerTool(),
        ]
        
        super().__init__(
            name="ManagerAgent",
            tools=core_tools,
            model=model,
            planning_interval=MULTI_AGENT_CONFIG["manager_planning_interval"],
            description="Coordinates multi-agent system for complex problem solving"
        )
        
        self.specialized_agents = specialized_agents or {}
        self.planning_history = []
        self.fact_summary = {}
        
        logger.info("Initialized ManagerAgent with coordination capabilities")
    
    def process_task(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process complex task using multi-agent coordination
        
        Args:
            task: The main task to solve
            context: Additional context information
            
        Returns:
            Comprehensive results from all agents
        """
        logger.info(f"ManagerAgent processing task: {task[:100]}...")
        
        # Create comprehensive context
        full_context = self._build_context(task, context)
        
        # Initial task analysis and planning
        analysis = self._analyze_task(task, full_context)
        
        # Execute based on analysis
        if analysis["complexity"] == "simple":
            return self._handle_simple_task(task, full_context)
        else:
            return self._handle_complex_task(task, analysis, full_context)
    
    def _build_context(self, task: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Build comprehensive context for task execution
        """
        base_context = {
            "task": task,
            "timestamp": datetime.now().isoformat(),
            "available_agents": list(self.specialized_agents.keys()),
            "fact_summary": self.fact_summary,
            "planning_history": self.planning_history[-5:],  # Last 5 plans
        }
        
        if context:
            base_context.update(context)
        
        return base_context
    
    def _analyze_task(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze task complexity and required capabilities
        """
        analysis_prompt = f"""
        Analyze this task for complexity and required capabilities:
        
        Task: {task}
        
        Consider:
        1. Does this require web research?
        2. Does this require file analysis?
        3. Does this require multi-step reasoning?
        4. Does this require multiple data sources?
        5. Does this require specialized knowledge?
        
        Return analysis in format:
        complexity: [simple/moderate/complex]
        required_capabilities: [list of needed capabilities]
        suggested_approach: [brief strategy]
        """
        
        try:
            # Use the agent's LLM for analysis
            analysis_result = self.agent.run(analysis_prompt)
            
            # Parse analysis (simplified)
            complexity = "complex"  # Default to complex for safety
            if "simple" in analysis_result.lower():
                complexity = "simple"
            elif "moderate" in analysis_result.lower():
                complexity = "moderate"
            
            return {
                "complexity": complexity,
                "raw_analysis": analysis_result,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Task analysis error: {str(e)}")
            return {
                "complexity": "complex",  # Default to complex
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _handle_simple_task(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle simple tasks directly
        """
        logger.info("Handling simple task directly")
        
        result = self.run(task, context)
        
        # Update fact summary
        if result["success"]:
            self._update_fact_summary(task, result["result"])
        
        return {
            "success": True,
            "approach": "direct",
            "result": result,
            "agents_involved": ["ManagerAgent"],
            "planning_steps": 1,
        }
    
    def _handle_complex_task(self, task: str, analysis: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle complex tasks using multi-agent coordination
        """
        logger.info("Handling complex task with multi-agent coordination")
        
        # Create execution plan
        plan = self._create_execution_plan(task, analysis, context)
        
        # Execute plan with coordination
        results = self._execute_coordinated_plan(plan, context)
        
        # Synthesize final answer
        final_result = self._synthesize_results(task, results)
        
        return {
            "success": True,
            "approach": "coordinated",
            "plan": plan,
            "agent_results": results,
            "final_result": final_result,
            "agents_involved": list(results.keys()),
            "planning_steps": len(self.planning_history),
        }
    
    def _create_execution_plan(self, task: str, analysis: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create detailed execution plan for complex tasks
        """
        planning_prompt = f"""
        Create a detailed execution plan for this complex task:
        
        Task: {task}
        Context: {context}
        Available Agents: {list(self.specialized_agents.keys())}
        
        Create a step-by-step plan that:
        1. Breaks down the task into subtasks
        2. Assigns each subtask to appropriate agents
        3. Defines information flow between agents
        4. Includes verification steps
        
        Return plan in structured format.
        """
        
        try:
            plan_result = self.agent.run(planning_prompt)
            
            plan = {
                "main_task": task,
                "subtasks": [],
                "agent_assignments": {},
                "execution_order": [],
                "verification_points": [],
                "raw_plan": plan_result,
                "timestamp": datetime.now().isoformat()
            }
            
            self.planning_history.append(plan)
            
            return plan
            
        except Exception as e:
            logger.error(f"Planning error: {str(e)}")
            return {
                "error": str(e),
                "fallback_strategy": "sequential_agent_execution",
                "timestamp": datetime.now().isoformat()
            }
    
    def _execute_coordinated_plan(self, plan: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the coordinated plan using specialized agents
        """
        results = {}
        
        # Execute with each specialized agent
        for agent_name, agent in self.specialized_agents.items():
            try:
                logger.info(f"Deploying {agent_name}")
                
                # Customize task for each agent based on plan
                agent_task = self._create_agent_task(agent_name, plan, context)
                
                # Execute with specialized agent
                agent_result = agent.process_task(agent_task, context)
                results[agent_name] = agent_result
                
                # Update fact summary with agent findings
                if agent_result.get("success"):
                    self._update_fact_summary(f"{agent_name} findings", agent_result)
                
            except Exception as e:
                logger.error(f"Error with {agent_name}: {str(e)}")
                results[agent_name] = {
                    "success": False,
                    "error": str(e),
                    "agent": agent_name
                }
        
        return results
    
    def _create_agent_task(self, agent_name: str, plan: Dict[str, Any], context: Dict[str, Any]) -> str:
        """
        Create specialized task for each agent
        """
        base_task = plan.get("main_task", "")
        
        if agent_name == "WebSearchAgent":
            return f"Research and gather information for: {base_task}"
        elif agent_name == "FileAnalysisAgent":
            return f"Analyze any relevant files or documents for: {base_task}"
        else:
            return f"Apply your specialized capabilities to: {base_task}"
    
    def _synthesize_results(self, original_task: str, agent_results: Dict[str, Any]) -> str:
        """
        Synthesize results from all agents into final answer
        """
        synthesis_prompt = f"""
        Synthesize the following agent results into a comprehensive final answer:
        
        Original Task: {original_task}
        
        Agent Results:
        {agent_results}
        
        Fact Summary:
        {self.fact_summary}
        
        Create a coherent final answer that addresses the original task using all available information.
        """
        
        try:
            final_answer = self.agent.run(synthesis_prompt)
            return final_answer
            
        except Exception as e:
            logger.error(f"Synthesis error: {str(e)}")
            return f"Error synthesizing results: {str(e)}"
    
    def _update_fact_summary(self, task: str, result: Any) -> None:
        """
        Update running summary of facts discovered
        """
        self.fact_summary[datetime.now().isoformat()] = {
            "task": task,
            "result": str(result)[:500],  # Limit length
            "type": type(result).__name__
        }
        
        # Keep only recent facts to prevent context overflow
        if len(self.fact_summary) > 20:
            oldest_keys = sorted(self.fact_summary.keys())[:5]
            for key in oldest_keys:
                del self.fact_summary[key]
    
    def add_specialized_agent(self, name: str, agent: BaseAgent) -> None:
        """
        Add a specialized agent to the coordination system
        """
        self.specialized_agents[name] = agent
        logger.info(f"Added specialized agent: {name}")
    
    def get_planning_history(self) -> List[Dict[str, Any]]:
        """
        Get recent planning history
        """
        return self.planning_history
    
    def get_fact_summary(self) -> Dict[str, Any]:
        """
        Get current fact summary
        """
        return self.fact_summary