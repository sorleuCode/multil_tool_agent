"""
Base agent class using smolagents framework
Provides common functionality for all specialized agents
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from smolagents import CodeAgent, Tool
from config import AGENT_CONFIG, LLM_CONFIG
import logging

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Base class for all agents in the system
    Uses smolagents CodeAgent as the foundation
    """
    
    def __init__(
        self,
        name: str,
        tools: List[Tool],
        model,
        planning_interval: int = 2,
        description: str = ""
    ):
        """
        Initialize base agent with smolagents framework
        
        Args:
            name: Agent identifier
            tools: List of available tools
            model: LLM model to use
            planning_interval: How often to plan (in steps)
            description: Agent purpose description
        """
        self.name = name
        self.description = description
        self.planning_interval = planning_interval
        
        # Create smolagents CodeAgent
        self.agent = CodeAgent(
            tools=tools,
            model=model,
            name=name,
            description=description,
            max_iterations=AGENT_CONFIG["max_iterations"],
        )
        
        logger.info(f"Initialized {self.name} agent with {len(tools)} tools")
    
    @abstractmethod
    def process_task(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a specific task - to be implemented by subclasses
        
        Args:
            task: The task description
            context: Optional context information
            
        Returns:
            Dictionary with results and metadata
        """
        pass
    
    def run(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute the agent on a task with error handling
        
        Args:
            task: Task to execute
            context: Optional context
            
        Returns:
            Execution results
        """
        try:
            logger.info(f"{self.name} executing task: {task[:100]}...")
            
            # Add planning context if available
            if context:
                enhanced_task = f"Context: {context}\n\nTask: {task}"
            else:
                enhanced_task = task
            
            # Execute using smolagents
            result = self.agent.run(enhanced_task)
            
            return {
                "success": True,
                "result": result,
                "agent": self.name,
                "task": task,
            }
            
        except Exception as e:
            logger.error(f"Error in {self.name}: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "agent": self.name,
                "task": task,
            }
    
    def add_tool(self, tool: Tool) -> None:
        """Add a new tool to the agent"""
        self.agent.tools.append(tool)
        logger.info(f"Added tool {tool.name} to {self.name}")
    
    def get_tools(self) -> List[Tool]:
        """Get list of available tools"""
        return self.agent.tools
    
    def __str__(self) -> str:
        return f"{self.name} Agent: {self.description}"