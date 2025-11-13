"""
Web Search Agent specialized for internet research
Optimized for GAIA benchmark web-based questions
"""

from typing import List, Dict, Any, Optional
from smolagents import CodeAgent
from .base_agent import BaseAgent
from tools import (
    DuckDuckGoSearchTool,
    VisitWebTool,
    FindInPageTool,
    WebBrowserTool,
)
from config import MULTI_AGENT_CONFIG
import logging

logger = logging.getLogger(__name__)


class WebSearchAgent(BaseAgent):
    """
    Specialized agent for web search and information gathering
    Based on Hugging Face's successful GAIA benchmark approach
    """
    
    def __init__(self, model):
        """
        Initialize web search agent with comprehensive web tools
        """
        
        # Web-specific tools
        web_tools = [
            DuckDuckGoSearchTool(),
            VisitWebTool(),
            FindInPageTool(),
            WebBrowserTool(),
        ]
        
        super().__init__(
            name="WebSearchAgent",
            tools=web_tools,
            model=model,
            planning_interval=MULTI_AGENT_CONFIG["specialized_planning_interval"],
            description="Specialized in web research and information gathering"
        )
        
        self.search_history = []
        self.visited_urls = set()
        
        logger.info("Initialized WebSearchAgent with web browsing capabilities")
    
    def process_task(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process web search tasks with specialized strategy
        """
        logger.info(f"WebSearchAgent processing: {task[:100]}...")
        
        # Analyze if this is a search or browse task
        search_strategy = self._determine_search_strategy(task, context)
        
        if search_strategy["type"] == "direct_search":
            return self._execute_direct_search(task, search_strategy, context)
        elif search_strategy["type"] == "multi_step_research":
            return self._execute_multi_step_research(task, search_strategy, context)
        else:
            return self._execute_exploratory_search(task, search_strategy, context)
    
    def _determine_search_strategy(self, task: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Determine the best search strategy for the task
        """
        strategy_prompt = f"""
        Analyze this web search task and determine the best strategy:
        
        Task: {task}
        Context: {context}
        
        Consider:
        1. Does this need broad search or specific URL visits?
        2. Are there specific keywords or phrases to search for?
        3. Does this require multiple search iterations?
        4. Are there specific websites or domains to focus on?
        
        Return strategy recommendation.
        """
        
        try:
            # Use agent's reasoning capability
            strategy_analysis = self.agent.run(strategy_prompt)
            
            # Determine strategy based on analysis
            if "specific website" in strategy_analysis.lower() or "exact url" in strategy_analysis.lower():
                strategy_type = "direct_browse"
            elif "multiple searches" in strategy_analysis.lower() or "research" in strategy_analysis.lower():
                strategy_type = "multi_step_research"
            else:
                strategy_type = "direct_search"
            
            return {
                "type": strategy_type,
                "analysis": strategy_analysis,
                "keywords": self._extract_keywords(task),
            }
            
        except Exception as e:
            logger.error(f"Strategy determination error: {str(e)}")
            return {
                "type": "direct_search",  # Default fallback
                "error": str(e),
                "keywords": self._extract_keywords(task),
            }
    
    def _extract_keywords(self, task: str) -> List[str]:
        """
        Extract key search terms from the task
        """
        # Simple keyword extraction - in practice, could be more sophisticated
        words = task.split()
        keywords = [word.strip(".,!?") for word in words if len(word) > 3]
        return keywords[:10]  # Limit to top 10 keywords
    
    def _execute_direct_search(self, task: str, strategy: Dict[str, Any], context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Execute direct search strategy
        """
        logger.info("Executing direct search strategy")
        
        search_queries = self._generate_search_queries(task, strategy)
        all_results = []
        
        for query in search_queries:
            try:
                # Use DuckDuckGo search
                search_tool = DuckDuckGoSearchTool()
                search_result = search_tool.forward(query, max_results=5)
                
                search_record = {
                    "query": query,
                    "results": search_result,
                    "timestamp": self._get_timestamp(),
                }
                all_results.append(search_record)
                self.search_history.append(search_record)
                
                # If we found good results, visit top result
                if "No results" not in search_result and len(all_results) <= 3:
                    top_url = self._extract_top_url(search_result)
                    if top_url and top_url not in self.visited_urls:
                        visit_result = self._visit_and_analyze(top_url, task)
                        all_results.append(visit_result)
                
            except Exception as e:
                logger.error(f"Search error for '{query}': {str(e)}")
                all_results.append({
                    "query": query,
                    "error": str(e),
                    "timestamp": self._get_timestamp(),
                })
        
        return {
            "success": True,
            "strategy": "direct_search",
            "search_queries": search_queries,
            "results": all_results,
            "urls_visited": list(self.visited_urls),
        }
    
    def _execute_multi_step_research(self, task: str, strategy: Dict[str, Any], context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Execute multi-step research strategy
        """
        logger.info("Executing multi-step research strategy")
        
        research_steps = self._plan_research_steps(task, strategy)
        step_results = []
        
        for i, step in enumerate(research_steps):
            try:
                logger.info(f"Research step {i+1}: {step['description']}")
                
                if step["action"] == "search":
                    search_tool = DuckDuckGoSearchTool()
                    result = search_tool.forward(step["query"], max_results=step.get("max_results", 5))
                    
                    step_result = {
                        "step": i+1,
                        "action": "search",
                        "query": step["query"],
                        "results": result,
                    }
                    
                elif step["action"] == "visit":
                    if step["url"] not in self.visited_urls:
                        visit_result = self._visit_and_analyze(step["url"], step.get("purpose", task))
                        step_result = {
                            "step": i+1,
                            "action": "visit",
                            "url": step["url"],
                            "results": visit_result,
                        }
                    else:
                        step_result = {
                            "step": i+1,
                            "action": "skip",
                            "reason": "URL already visited",
                        }
                
                step_results.append(step_result)
                self.search_history.append(step_result)
                
                # Update strategy based on findings
                if i < len(research_steps) - 1:
                    strategy = self._update_strategy_based_on_findings(strategy, step_result)
                
            except Exception as e:
                logger.error(f"Research step {i+1} error: {str(e)}")
                step_results.append({
                    "step": i+1,
                    "error": str(e),
                })
        
        return {
            "success": True,
            "strategy": "multi_step_research",
            "research_steps": research_steps,
            "step_results": step_results,
            "urls_visited": list(self.visited_urls),
        }
    
    def _execute_exploratory_search(self, task: str, strategy: Dict[str, Any], context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Execute exploratory search strategy
        """
        logger.info("Executing exploratory search strategy")
        
        # Start with broad search
        broad_query = self._generate_broad_query(task)
        search_tool = DuckDuckGoSearchTool()
        broad_results = search_tool.forward(broad_query, max_results=10)
        
        # Analyze results to find directions
        directions = self._extract_search_directions(broad_results, task)
        
        # Explore each direction
        exploration_results = []
        for direction in directions[:5]:  # Limit explorations
            try:
                direction_result = self._explore_direction(direction, task)
                exploration_results.append(direction_result)
            except Exception as e:
                logger.error(f"Exploration error for '{direction}': {str(e)}")
        
        return {
            "success": True,
            "strategy": "exploratory_search",
            "broad_query": broad_query,
            "broad_results": broad_results,
            "exploration_directions": directions,
            "exploration_results": exploration_results,
            "urls_visited": list(self.visited_urls),
        }
    
    def _generate_search_queries(self, task: str, strategy: Dict[str, Any]) -> List[str]:
        """
        Generate effective search queries
        """
        keywords = strategy.get("keywords", [])
        
        queries = [
            task,  # Original task as query
            " ".join(keywords[:5]),  # Top keywords
        ]
        
        # Add specific queries based on task type
        if "when" in task.lower() or "date" in task.lower():
            queries.append(f"date timeline {task}")
        elif "where" in task.lower() or "location" in task.lower():
            queries.append(f"location place {task}")
        elif "who" in task.lower() or "person" in task.lower():
            queries.append(f"person biography {task}")
        
        return queries[:5]  # Limit queries
    
    def _visit_and_analyze(self, url: str, purpose: str) -> Dict[str, Any]:
        """
        Visit URL and analyze content for specific purpose
        """
        try:
            self.visited_urls.add(url)
            
            # Visit the page
            visit_tool = VisitWebTool()
            page_content = visit_tool.forward(url)
            
            if "Error" in page_content:
                return {
                    "url": url,
                    "error": page_content,
                    "purpose": purpose,
                }
            
            # Analyze content for the purpose
            analysis_prompt = f"""
            Analyze this webpage content for the following purpose:
            
            Purpose: {purpose}
            
            Webpage Content: {page_content[:2000]}...
            
            Extract:
            1. Key information relevant to the purpose
            2. Any specific facts, dates, names, or numbers
            3. Related topics or links to investigate
            4. Quality assessment of the information
            
            Return concise analysis.
            """
            
            analysis_result = self.agent.run(analysis_prompt)
            
            return {
                "url": url,
                "purpose": purpose,
                "content_summary": page_content[:500] + "...",
                "analysis": analysis_result,
                "timestamp": self._get_timestamp(),
            }
            
        except Exception as e:
            return {
                "url": url,
                "purpose": purpose,
                "error": str(e),
            }
    
    def _plan_research_steps(self, task: str, strategy: Dict[str, Any]) -> List[Dict[str, Any]]:
     """
     Plan multi-step research approach
     """
     keywords = strategy.get("keywords", [])
    
    steps = [
        {
            "step": 1,
            "action": "search",
            "description": "Broad overview search",
            "query": f"overview {task}",
            "max_results": 10,
        },
        {
            "step": 2,
            "action": "search",
            "description": "Specific aspect search",
            "query": " ".join(keywords[:3]),
            "max_results": 5,
        }
    ]
    
    # Add more specific steps based on keywords
    for i, keyword in enumerate(keywords[3:6], 3):
        steps.append({
            "step": i,
            "action": "search",
            "description": f"Detailed search for {keyword}",
            "query": keyword,
            "max_results": 3,
        })
    
    return steps

    def _extract_top_url(self, search_results: str) -> Optional[str]:
     """
        Extract top URL from search results
                  """
                 lines = search_results.split('\n')
             for line in lines:
            if "URL:" in line and "http" in line:
             # Extract URL from line like "   URL: https://example.com"
             url_part = line.split("URL:")[1].strip()
             if url_part.startswith("http"):
             return url_part.split()[0]  # Get just the URL
        return None
    
    def _generate_broad_query(self, task: str) -> str:
        """
        Generate broad exploratory query
        """
        return f"comprehensive overview {task} information research"
    
    def _extract_search_directions(self, search_results: str, original_task: str) -> List[str]:
        """
        Extract potential search directions from broad results
        """
        # Simple extraction - could be more sophisticated
        directions = []
        
        # Look for key phrases that suggest new directions
        key_phrases = ["related to", "associated with", "including", "such as", "for example"]
        
        for phrase in key_phrases:
            if phrase in search_results.lower():
                # Extract some context around the phrase
                start = search_results.lower().find(phrase)
                if start != -1:
                    context = search_results[max(0, start-50):start+200]
                    directions.append(context.strip())
        
        # If no specific directions, use task-related terms
        if not directions:
            task_words = original_task.split()
            for word in task_words[1:4]:  # Skip first word, take next 3
                if len(word) > 4:
                    directions.append(f"{word} {original_task}")
        
        return directions[:5]  # Limit directions
    
    def _explore_direction(self, direction: str, original_task: str) -> Dict[str, Any]:
        """
        Explore a specific search direction
        """
        search_query = f"{direction} {original_task}"
        
        search_tool = DuckDuckGoSearchTool()
        search_results = search_tool.forward(search_query, max_results=5)
        
        return {
            "direction": direction,
            "query": search_query,
            "results": search_results,
            "timestamp": self._get_timestamp(),
        }
    
    def _update_strategy_based_on_findings(self, strategy: Dict[str, Any], findings: Dict[str, Any]) -> Dict[str, Any]:
        """
        Dynamically update search strategy based on findings
        """
        # Simple update - could be more sophisticated
        if "results" in findings and findings["results"]:
            strategy["findings_so_far"] = findings["results"]
        
        return strategy
    
    def _get_timestamp(self) -> str:
        """
        Get current timestamp
        """
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_search_history(self) -> List[Dict[str, Any]]:
        """
        Get search history for analysis
        """
        return self.search_history
    
    def get_visited_urls(self) -> set:
        """
        Get set of visited URLs
        """
        return self.visited_urls.copy()
    
    def clear_history(self) -> None:
        """
        Clear search history and visited URLs
        """
        self.search_history.clear()
        self.visited_urls.clear()
        logger.info("Cleared WebSearchAgent history")