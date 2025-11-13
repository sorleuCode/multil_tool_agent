"""
Configuration settings for the Hugging Face Agent Course final project
Based on smolagents framework as recommended by the course
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# LLM Configuration
LLM_CONFIG = {
    "model_name": os.getenv("LLM_MODEL_NAME", "gpt-4o-mini"),
    "api_key": os.getenv("OPENAI_API_KEY", ""),
    "temperature": 0.7,
    "max_tokens": 4000,
}

# Agent Configuration
AGENT_CONFIG = {
    "planning_interval": 2,  # Plan every N steps (recommended: 2 for manager, 5 for specialized)
    "max_iterations": 50,
    "timeout_seconds": 300,
}

# Tool Configuration
TOOL_CONFIG = {
    "web_search": {
        "max_results": 10,
        "timeout": 30,
    },
    "file_processing": {
        "max_file_size_mb": 100,
        "supported_formats": [".pdf", ".txt", ".docx", ".xlsx", ".png", ".jpg", ".jpeg"],
    },
    "web_browser": {
        "wait_time": 2,
        "max_pages": 5,
    }
}

# Multi-Agent Configuration
MULTI_AGENT_CONFIG = {
    "manager_planning_interval": 2,
    "specialized_planning_interval": 5,
    "max_agent_depth": 3,
}

# GAIA Benchmark Configuration
GAIA_CONFIG = {
    "target_score": 0.30,  # 30% minimum requirement
    "validation_split": 0.2,
    "max_questions": 100,  # For testing subset
}

# Logging and Monitoring
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file_name": "agent_logs.log",
}