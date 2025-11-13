import os
import re
import json
import requests
import pandas as pd
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import math
import ast
import urllib.parse

# Web search capabilities
try:
    from duckduckgo_search import DDGS
    import wikipedia
    WEB_SEARCH_AVAILABLE = True
except ImportError:
    WEB_SEARCH_AVAILABLE = False
    print("Web search libraries not available. Install with: pip install duckduckgo-search wikipedia")

# For file processing
try:
    import PyPDF2
    import docx
    from bs4 import BeautifulSoup
    FILE_PROCESSING_AVAILABLE = True
except ImportError:
    FILE_PROCESSING_AVAILABLE = False
    print("File processing libraries not available. Install with: pip install PyPDF2 python-docx beautifulsoup4")

# For mathematical calculations
import numpy as np
from fractions import Fraction

@dataclass
class ToolResult:
    """Result from a tool execution"""
    success: bool
    data: Any
    error: Optional[str] = None

class WebSearchTool:
    """Tool for web searches and information retrieval"""
    
    def __init__(self):
        if WEB_SEARCH_AVAILABLE:
            try:
                self.ddgs = DDGS()
            except:
                self.ddgs = None
        else:
            self.ddgs = None
    
    def search(self, query: str, max_results: int = 5) -> ToolResult:
        """Perform web search and return results"""
        if not WEB_SEARCH_AVAILABLE or not self.ddgs:
            return ToolResult(success=False, data=None, error="Web search not available")
        
        try:
            results = []
            for result in self.ddgs.text(query, max_results=max_results):
                results.append({
                    'title': result.get('title', ''),
                    'snippet': result.get('body', ''),
                    'url': result.get('href', '')
                })
            return ToolResult(success=True, data=results)
        except Exception as e:
            return ToolResult(success=False, data=None, error=f"Web search error: {str(e)}")
    
    def get_wikipedia_summary(self, topic: str) -> ToolResult:
        """Get Wikipedia summary for a topic"""
        if not WEB_SEARCH_AVAILABLE:
            return ToolResult(success=False, data=None, error="Wikipedia not available")
        
        try:
            summary = wikipedia.summary(topic, sentences=3)
            return ToolResult(success=True, data=summary)
        except wikipedia.exceptions.DisambiguationError as e:
            options = e.options[:3]
            return ToolResult(success=True, data=f"Multiple options found: {', '.join(options)}")
        except Exception as e:
            return ToolResult(success=False, data=None, error=f"Wikipedia error: {str(e)}")

class CalculatorTool:
    """Tool for mathematical calculations and expressions"""
    
    def calculate(self, expression: str) -> ToolResult:
        """Evaluate mathematical expression"""
        try:
            # Clean and validate expression
            expression = expression.strip()
            
            # Handle common math functions
            expression = self._replace_math_functions(expression)
            
            # Safely evaluate
            result = self._safe_eval(expression)
            return ToolResult(success=True, data=result)
        except Exception as e:
            return ToolResult(success=False, data=None, error=f"Calculation error: {str(e)}")
    
    def _replace_math_functions(self, expr: str) -> str:
        """Replace common math function names with Python equivalents"""
        replacements = {
            'sin': 'math.sin',
            'cos': 'math.cos',
            'tan': 'math.tan',
            'log': 'math.log',
            'sqrt': 'math.sqrt',
            'pi': 'math.pi',
            'e': 'math.e',
            '^': '**'
        }
        
        for old, new in replacements.items():
            expr = expr.replace(old, new)
        return expr
    
    def _safe_eval(self, expr: str):
        """Safely evaluate mathematical expression"""
        allowed_names = {
            'math': math,
            'abs': abs,
            'min': min,
            'max': max,
            'round': round,
            'sum': sum
        }
        
        try:
            node = ast.parse(expr, mode='eval')
            return eval(compile(node, '<string>', 'eval'), {"__builtins__": {}}, allowed_names)
        except:
            # Fallback to basic arithmetic
            return eval(expr, {"__builtins__": {}}, allowed_names)

class FileProcessingTool:
    """Tool for processing various file types"""
    
    def read_pdf(self, file_path: str) -> ToolResult:
        """Extract text from PDF file"""
        if not FILE_PROCESSING_AVAILABLE:
            return ToolResult(success=False, data=None, error="PDF processing not available")
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                return ToolResult(success=True, data=text.strip())
        except Exception as e:
            return ToolResult(success=False, data=None, error=f"PDF reading error: {str(e)}")
    
    def read_docx(self, file_path: str) -> ToolResult:
        """Extract text from DOCX file"""
        if not FILE_PROCESSING_AVAILABLE:
            return ToolResult(success=False, data=None, error="DOCX processing not available")
        
        try:
            doc = docx.Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return ToolResult(success=True, data=text.strip())
        except Exception as e:
            return ToolResult(success=False, data=None, error=f"DOCX reading error: {str(e)}")
    
    def read_csv_summary(self, file_path: str) -> ToolResult:
        """Get summary of CSV file"""
        try:
            df = pd.read_csv(file_path)
            summary = {
                'shape': df.shape,
                'columns': list(df.columns),
                'head': df.head().to_dict('records'),
                'summary_stats': df.describe().to_dict() if df.select_dtypes(include=[np.number]).shape[1] > 0 else {}
            }
            return ToolResult(success=True, data=summary)
        except Exception as e:
            return ToolResult(success=False, data=None, error=f"CSV processing error: {str(e)}")

class ReasoningTool:
    """Tool for logical reasoning and problem decomposition"""
    
    def decompose_question(self, question: str) -> ToolResult:
        """Decompose complex question into sub-questions"""
        try:
            sub_questions = []
            
            # Look for multi-part questions
            if any(word in question.lower() for word in ['and', 'also', 'additionally', 'furthermore']):
                parts = re.split(r'\band\b|\balso\b|\badditionally\b|\bfurthermore\b', question, flags=re.IGNORECASE)
                sub_questions = [part.strip() for part in parts if part.strip()]
            
            # Look for numbered questions
            numbered_pattern = r'(\d+)\.\s*(.+?)(?=\d+\.|$)'
            matches = re.findall(numbered_pattern, question)
            if matches:
                sub_questions = [match[1].strip() for match in matches]
            
            # If no clear decomposition, treat as single question
            if not sub_questions:
                sub_questions = [question]
            
            return ToolResult(success=True, data=sub_questions)
        except Exception as e:
            return ToolResult(success=False, data=None, error=f"Reasoning error: {str(e)}")
    
    def extract_entities(self, text: str) -> ToolResult:
        """Extract key entities from text"""
        try:
            entities = {
                'numbers': re.findall(r'\d+(?:\.\d+)?', text),
                'dates': re.findall(r'\d{4}|\d{1,2}/\d{1,2}/\d{2,4}|\d{1,2}-\d{1,2}-\d{2,4}', text),
                'capitalized_words': re.findall(r'\b[A-Z][a-z]+\b', text),
                'questions': re.findall(r'\b(what|who|when|where|why|how|which)\b.*?\?', text, re.IGNORECASE)
            }
            return ToolResult(success=True, data=entities)
        except Exception as e:
            return ToolResult(success=False, data=None, error=f"Entity extraction error: {str(e)}")

class AdvancedAgent:
    """Advanced multi-tool agent for GAIA benchmark"""
    
    def __init__(self):
        self.web_search = WebSearchTool()
        self.calculator = CalculatorTool()
        self.file_processor = FileProcessingTool()
        self.reasoning = ReasoningTool()
        self.conversation_history = []
        
    def __call__(self, question: str) -> str:
        """Process question and return answer"""
        try:
            print(f"Processing question: {question[:100]}...")
            
            # Add to conversation history
            self.conversation_history.append({
                'timestamp': datetime.now().isoformat(),
                'question': question
            })
            
            # Analyze question type and route to appropriate handler
            question_type = self._classify_question(question)
            print(f"Classified as: {question_type}")
            
            # Route to appropriate handler
            if question_type == "mathematical":
                return self._handle_mathematical_question(question)
            elif question_type == "factual":
                return self._handle_factual_question(question)
            elif question_type == "reasoning":
                return self._handle_reasoning_question(question)
            elif question_type == "file_processing":
                return self._handle_file_question(question)
            else:
                return self._handle_general_question(question)
                
        except Exception as e:
            error_msg = f"Agent error: {str(e)}"
            print(error_msg)
            return "I encountered an error processing this question. Please try rephrasing it."
    
    def _classify_question(self, question: str) -> str:
        """Classify question type based on keywords and patterns"""
        question_lower = question.lower()
        
        # Mathematical questions - check for math keywords OR arithmetic operators
        math_keywords = ['calculate', 'compute', 'solve', 'equation', 'formula', 'sum', 'product', 'derivative', 'integral', 'percentage', 'ratio', 'area', 'radius', 'diameter']
        has_math_keywords = any(keyword in question_lower for keyword in math_keywords)
        has_arithmetic = re.search(r'\d+[\s\+\-\*\/x]\d+', question) is not None  # Include 'x' for multiplication
        has_numbers = re.search(r'\d+', question) is not None
        
        if has_math_keywords or has_arithmetic or (has_numbers and ('what' in question_lower or 'how' in question_lower)):
            return "mathematical"
        
        # File processing questions
        file_keywords = ['pdf', 'document', 'file', 'csv', 'excel', 'text', 'read']
        if any(keyword in question_lower for keyword in file_keywords):
            return "file_processing"
        
        # Reasoning questions
        reasoning_keywords = ['why', 'explain', 'reason', 'logic', 'conclusion', 'infer', 'deduce']
        if any(keyword in question_lower for keyword in reasoning_keywords):
            return "reasoning"
        
        # Factual questions
        factual_keywords = ['what', 'who', 'when', 'where', 'which', 'how many', 'definition']
        if any(keyword in question_lower for keyword in factual_keywords):
            return "factual"
        
        return "general"
    
    def _handle_mathematical_question(self, question: str) -> str:
        """Handle mathematical questions"""
        print("Handling mathematical question...")
        
        # Special case: Circle area calculation
        if 'circle' in question.lower() and 'area' in question.lower():
            radius_match = re.search(r'radius\s+(\d+(?:\.\d+)?)', question.lower())
            if radius_match:
                radius = float(radius_match.group(1))
                area = math.pi * radius * radius
                return f"{area:.2f}"
        
        # Special case: Square root
        if 'square root' in question.lower() or 'sqrt' in question.lower():
            number_match = re.search(r'(\d+(?:\.\d+)?)', question)
            if number_match:
                number = float(number_match.group(1))
                sqrt_val = math.sqrt(number)
                return f"{sqrt_val}"
        
        # Extract mathematical expression
        expression = self._extract_math_expression(question)
        if expression:
            result = self.calculator.calculate(expression)
            if result.success:
                return f"{result.data}"
        
        # If no expression found, try to parse numbers and operations
        numbers = re.findall(r'\d+(?:\.\d+)?', question)
        if len(numbers) >= 2:
            # Simple arithmetic based on keywords
            if 'sum' in question.lower() or 'total' in question.lower():
                return f"{sum(float(n) for n in numbers)}"
            elif 'product' in question.lower():
                product = 1
                for n in numbers:
                    product *= float(n)
                return f"{product}"
        
        # Fallback to web search for mathematical concepts
        search_result = self.web_search.search(f"mathematics {question}")
        if search_result.success and search_result.data:
            return f"{search_result.data[0]['snippet']}"
        
        return "I couldn't solve this mathematical problem. Please provide more specific details."
    
    def _handle_factual_question(self, question: str) -> str:
        """Handle factual questions requiring information retrieval"""
        print("Handling factual question...")
        
        # Try web search first for better results
        search_result = self.web_search.search(question)
        if search_result.success and search_result.data:
            best_result = search_result.data[0]
            return f"{best_result['snippet']}"
        
        # Try Wikipedia for well-known topics (but avoid common words)
        entities = self.reasoning.extract_entities(question)
        if entities.success and entities.data['capitalized_words']:
            # Filter out common words that might cause disambiguation issues
            common_words = ['what', 'who', 'when', 'where', 'why', 'how', 'which', 'the', 'and', 'or']
            capitalized_words = [word for word in entities.data['capitalized_words'] if word.lower() not in common_words]
            
            if capitalized_words:
                topic = capitalized_words[0]
                wiki_result = self.web_search.get_wikipedia_summary(topic)
                if wiki_result.success and 'Multiple options found' not in wiki_result.data:
                    return f"{wiki_result.data}"
        
        return "I couldn't find specific information about this topic. Please try rephrasing the question."
    
    def _handle_reasoning_question(self, question: str) -> str:
        """Handle reasoning and logic questions"""
        print("Handling reasoning question...")
        
        # Decompose complex questions
        decomposition = self.reasoning.decompose_question(question)
        if decomposition.success and len(decomposition.data) > 1:
            answers = []
            for sub_question in decomposition.data:
                answer = self._handle_general_question(sub_question)
                answers.append(answer)
            return " ".join(answers)
        
        # For single reasoning questions, use web search for similar problems
        search_result = self.web_search.search(f"logic reasoning {question}")
        if search_result.success and search_result.data:
            return f"{search_result.data[0]['snippet']}"
        
        return "This requires complex reasoning. Let me search for more information."
    
    def _handle_file_question(self, question: str) -> str:
        """Handle questions about file processing"""
        print("Handling file processing question...")
        
        # This would need actual file paths in real scenarios
        # For now, provide guidance on file processing capabilities
        if 'pdf' in question.lower():
            return "I can process PDF files to extract text content. Please provide the file path."
        elif 'csv' in question.lower() or 'excel' in question.lower():
            return "I can analyze CSV files and provide summaries, statistics, and data insights."
        elif 'word' in question.lower() or 'docx' in question.lower():
            return "I can extract text from Word documents for analysis."
        
        return "I can process various file types including PDF, CSV, and Word documents."
    
    def _handle_general_question(self, question: str) -> str:
        """Handle general questions using multiple approaches"""
        print("Handling general question...")
        
        # Try web search first
        search_result = self.web_search.search(question)
        if search_result.success and search_result.data:
            return f"{search_result.data[0]['snippet']}"
        
        # Try Wikipedia
        entities = self.reasoning.extract_entities(question)
        if entities.success and entities.data['capitalized_words']:
            for entity in entities.data['capitalized_words'][:3]:
                wiki_result = self.web_search.get_wikipedia_summary(entity)
                if wiki_result.success:
                    return f"{wiki_result.data}"
        
        return "I'm not sure about this question. Could you provide more context or rephrase it?"
    
    def _extract_math_expression(self, question: str) -> Optional[str]:
        """Extract mathematical expression from question"""
        # Look for expressions with operators
        patterns = [
            r'(\d+(?:\.\d+)?\s*[\+\-\*\/x]\s*\d+(?:\.\d+)?(?:\s*[\+\-\*\/x]\s*\d+(?:\.\d+)?)*)',
            r'calculate\s+(.+)',
            r'solve\s+(.+)',
            r'what\s+is\s+the\s+(.+)',
            r'what\s+is\s+(.+)',
            r'compute\s+(.+)',
            r'find\s+(.+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, question, re.IGNORECASE)
            if match:
                expr = match.group(1).strip()
                # Clean up common words but preserve numbers and operators
                expr = re.sub(r'\b(square\s+root|square|root|of|the|value|result|area|circle|with|radius|pi)\b', '', expr, flags=re.IGNORECASE)
                expr = expr.replace('x', '*')  # Replace x with * for multiplication
                expr = expr.strip()
                if expr and re.search(r'\d', expr):  # Ensure it still has numbers
                    return expr
        
        # Look for simple arithmetic patterns
        simple_math = re.search(r'(\d+(?:\.\d+)?\s*[\+\-\*\/]\s*\d+(?:\.\d+)?)', question)
        if simple_math:
            return simple_math.group(1)
        
        # Direct number extraction for simple cases
        if re.match(r'^\s*\d+\s*$', question.strip()):
            return question.strip()
        
        return None

# Test the agent
if __name__ == "__main__":
    agent = AdvancedAgent()
    
    # Test questions
    test_questions = [
        "What is the capital of France?",
        "Calculate 15 + 27 * 3",
        "Who wrote Romeo and Juliet?",
        "What is the square root of 144?",
        "Explain why the sky is blue"
    ]
    
    for question in test_questions:
        print(f"\nQ: {question}")
        answer = agent(question)
        print(f"A: {answer}")