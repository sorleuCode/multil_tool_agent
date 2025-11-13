"""
Hugging Face Agent Course - Multi-Agent System
Based on smolagents framework for GAIA benchmark
"""

from .base_agent import BaseAgent
from .manager_agent import ManagerAgent
from .web_search_agent import WebSearchAgent
from .file_analysis_agent import FileAnalysisAgent

__version__ = "1.0.0"
__author__ = "Hugging Face Agent Course Student"

__all__ = [
    "BaseAgent",
    "ManagerAgent", 
    "WebSearchAgent",
    "FileAnalysisAgent",
]