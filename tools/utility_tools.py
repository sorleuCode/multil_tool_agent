"""
Utility tools for general-purpose operations
Designed for smolagents framework
"""

from typing import List, Dict, Any, Optional
import json
import re
from datetime import datetime
from smolagents import Tool
import logging

logger = logging.getLogger(__name__)


class CodeExecutorTool(Tool):
    """
    Safe code execution tool for Python expressions
    """
    
    name = "code_executor"
    description = "Execute simple Python expressions safely"
    
    inputs = {
        "code": {
            "type": "string",
            "description": "Python code to execute",
            "required": True,
        },
        "context": {
            "type": "object",
            "description": "Variables available to the code",
            "default": {},
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, code: str, context: Dict[str, Any] = {}) -> str:
        """
        Execute Python code safely
        """
        try:
            logger.info(f"Executing code: {code[:100]}...")
            
            # Create safe execution environment
            safe_globals = {
                "__builtins__": {
                    "len": len,
                    "str": str,
                    "int": int,
                    "float": float,
                    "bool": bool,
                    "list": list,
                    "dict": dict,
                    "set": set,
                    "tuple": tuple,
                    "range": range,
                    "enumerate": enumerate,
                    "zip": zip,
                    "max": max,
                    "min": min,
                    "sum": sum,
                    "abs": abs,
                    "round": round,
                    "sorted": sorted,
                    "reversed": reversed,
                    "print": print,
                    "datetime": datetime,
                }
            }
            
            # Add context variables
            safe_globals.update(context)
            
            # Execute code
            result = eval(code, safe_globals)
            
            return f"Code execution result: {result}"
            
        except Exception as e:
            logger.error(f"Code execution error: {str(e)}")
            return f"Error executing code: {str(e)}"


class TextProcessorTool(Tool):
    """
    Text processing and analysis tool
    """
    
    name = "text_processor"
    description = "Process and analyze text data"
    
    inputs = {
        "text": {
            "type": "string",
            "description": "Text to process",
            "required": True,
        },
        "operation": {
            "type": "string",
            "description": "Operation to perform: count_words, extract_keywords, summarize, clean",
            "default": "count_words",
            "nullable": True,
        },
        "parameters": {
            "type": "object",
            "description": "Additional parameters for the operation",
            "default": {},
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, text: str, operation: str = "count_words", parameters: Dict[str, Any] = {}) -> str:
        """
        Process text based on specified operation
        """
        try:
            logger.info(f"Processing text with operation: {operation}")
            
            if operation == "count_words":
                words = text.split()
                word_count = len(words)
                char_count = len(text)
                sentence_count = len([s for s in text.split('.') if s.strip()])
                
                return f"Word count: {word_count}, Character count: {char_count}, Sentence count: {sentence_count}"
            
            elif operation == "extract_keywords":
                # Simple keyword extraction
                words = text.lower().split()
                # Remove common stop words
                stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'}
                keywords = [word.strip('.,!?":;') for word in words if word.strip('.,!?":;') not in stop_words and len(word) > 3]
                
                # Count word frequency
                word_freq = {}
                for word in keywords:
                    word_freq[word] = word_freq.get(word, 0) + 1
                
                # Get top keywords
                top_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
                
                return f"Top keywords: {', '.join([f'{word}({count})' for word, count in top_keywords])}"
            
            elif operation == "summarize":
                # Simple text summarization
                sentences = [s.strip() for s in text.split('.') if s.strip()]
                max_sentences = parameters.get('max_sentences', 3)
                
                if len(sentences) <= max_sentences:
                    return text
                
                # Take first and last few sentences
                summary_sentences = sentences[:max_sentences//2] + sentences[-max_sentences//2:]
                return '. '.join(summary_sentences) + '.'
            
            elif operation == "clean":
                # Clean text
                # Remove extra whitespace
                cleaned = re.sub(r'\s+', ' ', text)
                # Remove special characters except basic punctuation
                cleaned = re.sub(r'[^\w\s.,!?-]', '', cleaned)
                # Trim
                cleaned = cleaned.strip()
                
                return f"Cleaned text: {cleaned}"
            
            else:
                return f"Unknown operation: {operation}. Available: count_words, extract_keywords, summarize, clean"
                
        except Exception as e:
            logger.error(f"Text processing error: {str(e)}")
            return f"Error processing text: {str(e)}"


class DataAnalyzerTool(Tool):
    """
    Data analysis and statistics tool
    """
    
    name = "data_analyzer"
    description = "Analyze numerical data and calculate statistics"
    
    inputs = {
        "data": {
            "type": "string",
            "description": "Comma-separated numerical data or JSON array",
            "required": True,
        },
        "analysis_type": {
            "type": "string",
            "description": "Type of analysis: basic_stats, trends, distribution",
            "default": "basic_stats",
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, data: str, analysis_type: str = "basic_stats") -> str:
        """
        Analyze numerical data
        """
        try:
            logger.info(f"Analyzing data with type: {analysis_type}")
            
            # Parse data
            if data.startswith('[') and data.endswith(']'):
                # JSON array
                import json
                numbers = json.loads(data)
            else:
                # Comma-separated values
                numbers = [float(x.strip()) for x in data.split(',') if x.strip()]
            
            if not numbers:
                return "No valid numerical data found"
            
            if analysis_type == "basic_stats":
                # Calculate basic statistics
                count = len(numbers)
                total = sum(numbers)
                average = total / count
                minimum = min(numbers)
                maximum = max(numbers)
                
                # Calculate median
                sorted_nums = sorted(numbers)
                if count % 2 == 0:
                    median = (sorted_nums[count//2 - 1] + sorted_nums[count//2]) / 2
                else:
                    median = sorted_nums[count//2]
                
                return f"Statistics: Count={count}, Sum={total:.2f}, Average={average:.2f}, Min={minimum:.2f}, Max={maximum:.2f}, Median={median:.2f}"
            
            elif analysis_type == "trends":
                # Simple trend analysis
                if len(numbers) < 2:
                    return "Need at least 2 data points for trend analysis"
                
                # Calculate simple linear trend
                n = len(numbers)
                x_sum = sum(range(n))
                y_sum = sum(numbers)
                xy_sum = sum(i * numbers[i] for i in range(n))
                x2_sum = sum(i * i for i in range(n))
                
                if n * x2_sum - x_sum * x_sum == 0:
                    slope = 0
                else:
                    slope = (n * xy_sum - x_sum * y_sum) / (n * x2_sum - x_sum * x_sum)
                
                if slope > 0.1:
                    trend = "Increasing"
                elif slope < -0.1:
                    trend = "Decreasing"
                else:
                    trend = "Stable"
                
                return f"Trend: {trend} (slope: {slope:.4f})"
            
            elif analysis_type == "distribution":
                # Simple distribution analysis
                sorted_nums = sorted(numbers)
                q1_index = len(sorted_nums) // 4
                q3_index = 3 * len(sorted_nums) // 4
                
                q1 = sorted_nums[q1_index]
                q3 = sorted_nums[q3_index]
                iqr = q3 - q1
                
                return f"Distribution: Q1={q1:.2f}, Q3={q3:.2f}, IQR={iqr:.2f}, Range={sorted_nums[-1] - sorted_nums[0]:.2f}"
            
            else:
                return f"Unknown analysis type: {analysis_type}. Available: basic_stats, trends, distribution"
                
        except Exception as e:
            logger.error(f"Data analysis error: {str(e)}")
            return f"Error analyzing data: {str(e)}"


class JSONProcessorTool(Tool):
    """
    JSON data processing tool
    """
    
    name = "json_processor"
    description = "Process and manipulate JSON data"
    
    inputs = {
        "json_data": {
            "type": "string",
            "description": "JSON string to process",
            "required": True,
        },
        "operation": {
            "type": "string",
            "description": "Operation to perform: validate, format, extract, count",
            "default": "validate",
            "nullable": True,
        },
        "path": {
            "type": "string",
            "description": "JSON path for extract operation",
            "default": "",
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, json_data: str, operation: str = "validate", path: str = "") -> str:
        """
        Process JSON data
        """
        try:
            logger.info(f"Processing JSON with operation: {operation}")
            
            if operation == "validate":
                try:
                    data = json.loads(json_data)
                    return f"Valid JSON: {type(data).__name__} with {len(data) if hasattr(data, '__len__') else 'N/A'} items"
                except json.JSONDecodeError as e:
                    return f"Invalid JSON: {str(e)}"
            
            elif operation == "format":
                try:
                    data = json.loads(json_data)
                    formatted = json.dumps(data, indent=2)
                    return f"Formatted JSON:\n{formatted}"
                except json.JSONDecodeError as e:
                    return f"Invalid JSON: {str(e)}"
            
            elif operation == "extract":
                if not path:
                    return "Error: Path required for extract operation"
                
                try:
                    data = json.loads(json_data)
                    # Simple path extraction (supports dot notation)
                    keys = path.split('.')
                    current = data
                    for key in keys:
                        if isinstance(current, dict) and key in current:
                            current = current[key]
                        else:
                            return f"Path not found: {path}"
                    
                    return f"Extracted value: {current}"
                except json.JSONDecodeError as e:
                    return f"Invalid JSON: {str(e)}"
            
            elif operation == "count":
                try:
                    data = json.loads(json_data)
                    if isinstance(data, dict):
                        return f"Object with {len(data)} keys"
                    elif isinstance(data, list):
                        return f"Array with {len(data)} items"
                    else:
                        return f"Single value: {data}"
                except json.JSONDecodeError as e:
                    return f"Invalid JSON: {str(e)}"
            
            else:
                return f"Unknown operation: {operation}. Available: validate, format, extract, count"
                
        except Exception as e:
            logger.error(f"JSON processing error: {str(e)}")
            return f"Error processing JSON: {str(e)}"