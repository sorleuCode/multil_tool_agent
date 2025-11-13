"""
Custom tools for the Hugging Face Agent Course final project
Designed for GAIA benchmark challenges
"""

from .web_tools import (
    DuckDuckGoSearchTool,
    WebBrowserTool,
    VisitWebTool,
    FindInPageTool,
)
from .file_tools import (
    FileInspectorTool,
    PDFProcessorTool,
    ExcelProcessorTool,
    ImageAnalyzerTool,
)
from .utility_tools import (
    CodeExecutorTool,
    TextProcessorTool,
    DataAnalyzerTool,
)

__all__ = [
    # Web Tools
    "DuckDuckGoSearchTool",
    "WebBrowserTool", 
    "VisitWebTool",
    "FindInPageTool",
    
    # File Tools
    "FileInspectorTool",
    "PDFProcessorTool",
    "ExcelProcessorTool",
    "ImageAnalyzerTool",
    
    # Utility Tools
    "CodeExecutorTool",
    "TextProcessorTool",
    "DataAnalyzerTool",
]