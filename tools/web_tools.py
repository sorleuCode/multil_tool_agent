"""
Web-based tools for agent interactions
Designed for smolagents framework
"""

from typing import List, Dict, Any, Optional
import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS
from smolagents import Tool
import logging
import time
from config import TOOL_CONFIG

logger = logging.getLogger(__name__)


class DuckDuckGoSearchTool(Tool):
    """
    Web search tool using DuckDuckGo API
    Based on smolagents tool format
    """
    
    name = "duckduckgo_search"
    description = "Search the web using DuckDuckGo for information"
    
    inputs = {
        "query": {
            "type": "string",
            "description": "Search query",
            "required": True,
        },
        "max_results": {
            "type": "integer", 
            "description": "Maximum number of results",
            "default": TOOL_CONFIG["web_search"]["max_results"],
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, query: str, max_results: int = 10) -> str:
        """
        Execute web search and return formatted results
        """
        try:
            logger.info(f"Searching for: {query}")
            
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
            
            if not results:
                return "No results found for the query."
            
            # Format results for agent consumption
            formatted_results = []
            for i, result in enumerate(results, 1):
                formatted_results.append(
                    f"{i}. {result.get('title', 'No title')}\n"
                    f"   URL: {result.get('href', 'No URL')}\n"
                    f"   Description: {result.get('body', 'No description')[:200]}..."
                )
            
            return "\n\n".join(formatted_results)
            
        except Exception as e:
            logger.error(f"Search error: {str(e)}")
            return f"Error performing search: {str(e)}"


class VisitWebTool(Tool):
    """
    Visit a specific webpage and extract content
    """
    
    name = "visit_webpage"
    description = "Visit a webpage and extract its content as markdown"
    
    inputs = {
        "url": {
            "type": "string",
            "description": "URL to visit",
            "required": True,
        },
        "wait_time": {
            "type": "integer",
            "description": "Time to wait for page load",
            "default": TOOL_CONFIG["web_browser"]["wait_time"],
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, url: str, wait_time: int = 2) -> str:
        """
        Visit webpage and extract content
        """
        try:
            logger.info(f"Visiting webpage: {url}")
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            # Parse content
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text
            text = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Limit content size
            max_length = 5000
            if len(text) > max_length:
                text = text[:max_length] + "... [content truncated]"
            
            return f"Content from {url}:\n\n{text}"
            
        except Exception as e:
            logger.error(f"Web visit error: {str(e)}")
            return f"Error visiting webpage: {str(e)}"


class FindInPageTool(Tool):
    """
    Search for specific text within webpage content
    """
    
    name = "find_in_page"
    description = "Search for specific text within a webpage"
    
    inputs = {
        "url": {
            "type": "string",
            "description": "URL to search in",
            "required": True,
        },
        "search_text": {
            "type": "string",
            "description": "Text to search for",
            "required": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, url: str, search_text: str) -> str:
        """
        Search for text in webpage
        """
        try:
            # First get page content
            visit_tool = VisitWebTool()
            page_content = visit_tool.forward(url)
            
            if "Error" in page_content:
                return page_content
            
            # Search for text
            if search_text.lower() in page_content.lower():
                # Extract context around the found text
                content_start = page_content.find(search_text)
                context_start = max(0, content_start - 200)
                context_end = min(len(page_content), content_start + len(search_text) + 200)
                
                context = page_content[context_start:context_end]
                return f"Found '{search_text}' in page:\n\n...{context}..."
            else:
                return f"'{search_text}' not found in the page content."
                
        except Exception as e:
            logger.error(f"Find in page error: {str(e)}")
            return f"Error searching in page: {str(e)}"


class WebBrowserTool(Tool):
    """
    Comprehensive web browser tool with multiple capabilities
    """
    
    name = "web_browser"
    description = "Advanced web browsing with multiple actions"
    
    inputs = {
        "action": {
            "type": "string",
            "description": "Action to perform: search, visit, find, navigate",
            "required": True,
        },
        "query": {
            "type": "string",
            "description": "Query or URL for the action",
            "required": True,
        },
        "parameters": {
            "type": "object",
            "description": "Additional parameters for the action",
            "default": {},
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def __init__(self):
        super().__init__()
        self.search_tool = DuckDuckGoSearchTool()
        self.visit_tool = VisitWebTool()
        self.find_tool = FindInPageTool()
    
    def forward(self, action: str, query: str, parameters: Dict[str, Any] = {}) -> str:
        """
        Execute web browser action
        """
        try:
            if action == "search":
                max_results = parameters.get("max_results", 10)
                return self.search_tool.forward(query, max_results)
            
            elif action == "visit":
                wait_time = parameters.get("wait_time", 2)
                return self.visit_tool.forward(query, wait_time)
            
            elif action == "find":
                search_text = parameters.get("search_text", "")
                if not search_text:
                    return "Error: search_text parameter required for find action"
                return self.find_tool.forward(query, search_text)
            
            else:
                return f"Unknown action: {action}. Available: search, visit, find"
                
        except Exception as e:
            logger.error(f"Web browser error: {str(e)}")
            return f"Error in web browser: {str(e)}"