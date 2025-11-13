"""
File processing tools for multi-modal agent capabilities
Designed for GAIA benchmark challenges
"""

from typing import List, Dict, Any, Optional
import os
import PyPDF2
from PIL import Image
import openpyxl
from docx import Document
from smolagents import Tool
import logging
from config import TOOL_CONFIG

logger = logging.getLogger(__name__)


class FileInspectorTool(Tool):
    """
    General file inspection and processing tool
    """
    
    name = "file_inspector"
    description = "Inspect and extract content from various file types"
    
    inputs = {
        "file_path": {
            "type": "string",
            "description": "Path to the file to inspect",
            "required": True,
        },
        "question": {
            "type": "string",
            "description": "Specific question about the file content",
            "default": "",
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, file_path: str, question: str = "") -> str:
        """
        Inspect file and extract relevant content
        """
        try:
            if not os.path.exists(file_path):
                return f"File not found: {file_path}"
            
            file_size = os.path.getsize(file_path)
            max_size = TOOL_CONFIG["file_processing"]["max_file_size_mb"] * 1024 * 1024
            
            if file_size > max_size:
                return f"File too large: {file_size / (1024*1024):.1f}MB > {max_size / (1024*1024)}MB limit"
            
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext == ".pdf":
                return self._process_pdf(file_path, question)
            elif file_ext in [".xlsx", ".xls"]:
                return self._process_excel(file_path, question)
            elif file_ext == ".docx":
                return self._process_word(file_path, question)
            elif file_ext in [".txt", ".md"]:
                return self._process_text(file_path, question)
            elif file_ext in [".png", ".jpg", ".jpeg"]:
                return self._process_image(file_path, question)
            else:
                return f"Unsupported file type: {file_ext}"
                
        except Exception as e:
            logger.error(f"File inspection error: {str(e)}")
            return f"Error inspecting file: {str(e)}"
    
    def _process_pdf(self, file_path: str, question: str) -> str:
        """Process PDF files"""
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                num_pages = len(reader.pages)
                
                text_content = []
                for page_num in range(min(num_pages, 10)):  # Limit to first 10 pages
                    page = reader.pages[page_num]
                    text = page.extract_text()
                    if text:
                        text_content.append(f"Page {page_num + 1}:\n{text}")
                
                content = "\n\n".join(text_content)
                
                if question:
                    # Simple question answering - in practice, you'd use more sophisticated methods
                    if question.lower() in content.lower():
                        return f"Found information about '{question}' in PDF: {file_path}"
                    else:
                        return f"Could not find specific information about '{question}' in PDF"
                
                return f"PDF Content ({num_pages} pages):\n\n{content[:3000]}..."
                
        except Exception as e:
            return f"Error processing PDF: {str(e)}"
    
    def _process_excel(self, file_path: str, question: str) -> str:
        """Process Excel files"""
        try:
            workbook = openpyxl.load_workbook(file_path, read_only=True)
            sheet_names = workbook.sheetnames
            
            content = []
            for sheet_name in sheet_names[:3]:  # Limit to first 3 sheets
                sheet = workbook[sheet_name]
                
                # Get first 10x10 cells
                rows = []
                for row in sheet.iter_rows(min_row=1, max_row=10, min_col=1, max_col=10):
                    row_data = []
                    for cell in row:
                        value = cell.value
                        row_data.append(str(value) if value is not None else "")
                    rows.append("\t".join(row_data))
                
                content.append(f"Sheet: {sheet_name}\n" + "\n".join(rows))
            
            workbook.close()
            return "Excel Content:\n\n" + "\n\n".join(content)
            
        except Exception as e:
            return f"Error processing Excel: {str(e)}"
    
    def _process_word(self, file_path: str, question: str) -> str:
        """Process Word documents"""
        try:
            doc = Document(file_path)
            
            content = []
            for paragraph in doc.paragraphs[:50]:  # Limit to first 50 paragraphs
                if paragraph.text.strip():
                    content.append(paragraph.text)
            
            return f"Word Document Content:\n\n" + "\n\n".join(content[:10])
            
        except Exception as e:
            return f"Error processing Word document: {str(e)}"
    
    def _process_text(self, file_path: str, question: str) -> str:
        """Process text files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                
                if question:
                    # Simple question answering
                    lines = content.split('\n')
                    relevant_lines = []
                    for line in lines:
                        if question.lower() in line.lower():
                            relevant_lines.append(line)
                    
                    if relevant_lines:
                        return f"Found relevant lines about '{question}':\n" + "\n".join(relevant_lines[:10])
                    else:
                        return f"No specific information found about '{question}'"
                
                return f"Text File Content:\n\n{content[:3000]}..."
                
        except Exception as e:
            return f"Error processing text file: {str(e)}"
    
    def _process_image(self, file_path: str, question: str) -> str:
        """Process image files"""
        try:
            with Image.open(file_path) as img:
                width, height = img.size
                format_info = img.format
                mode = img.mode
                
                info = f"Image Information:\n"
                info += f"Size: {width}x{height}\n"
                info += f"Format: {format_info}\n"
                info += f"Mode: {mode}\n"
                
                if question:
                    info += f"\nQuestion about image: {question}\n"
                    info += "Note: Advanced image analysis would require vision models"
                
                return info
                
        except Exception as e:
            return f"Error processing image: {str(e)}"


class PDFProcessorTool(Tool):
    """
    Specialized PDF processing tool
    """
    
    name = "pdf_processor"
    description = "Process PDF files with advanced options"
    
    inputs = {
        "file_path": {
            "type": "string",
            "description": "Path to PDF file",
            "required": True,
        },
        "page_range": {
            "type": "string",
            "description": "Page range to process (e.g., '1-5', 'all')",
            "default": "all",
            "nullable": True,
        },
        "extract_images": {
            "type": "boolean",
            "description": "Extract images from PDF",
            "default": False,
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, file_path: str, page_range: str = "all", extract_images: bool = False) -> str:
        """
        Process PDF with advanced options
        """
        try:
            if not os.path.exists(file_path):
                return f"PDF file not found: {file_path}"
            
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                num_pages = len(reader.pages)
                
                # Determine page range
                if page_range == "all":
                    start_page, end_page = 1, num_pages
                else:
                    if '-' in page_range:
                        start, end = page_range.split('-')
                        start_page, end_page = int(start), int(end)
                    else:
                        start_page = end_page = int(page_range)
                
                content = []
                for page_num in range(start_page - 1, min(end_page, num_pages)):
                    page = reader.pages[page_num]
                    text = page.extract_text()
                    if text:
                        content.append(f"Page {page_num + 1}:\n{text}")
                
                result = f"PDF Processing Result:\n"
                result += f"Total pages: {num_pages}\n"
                result += f"Processed pages: {start_page}-{min(end_page, num_pages)}\n\n"
                result += "Content:\n" + "\n\n".join(content)
                
                return result
                
        except Exception as e:
            return f"Error processing PDF: {str(e)}"


class ExcelProcessorTool(Tool):
    """
    Specialized Excel processing tool
    """
    
    name = "excel_processor"
    description = "Process Excel files with data analysis"
    
    inputs = {
        "file_path": {
            "type": "string",
            "description": "Path to Excel file",
            "required": True,
        },
        "sheet_name": {
            "type": "string",
            "description": "Specific sheet to process",
            "default": "",
            "nullable": True,
        },
        "analysis_type": {
            "type": "string", 
            "description": "Type of analysis: summary, data, formulas",
            "default": "summary",
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, file_path: str, sheet_name: str = "", analysis_type: str = "summary") -> str:
        """
        Process Excel file with analysis
        """
        try:
            if not os.path.exists(file_path):
                return f"Excel file not found: {file_path}"
            
            workbook = openpyxl.load_workbook(file_path, read_only=True)
            
            if sheet_name and sheet_name in workbook.sheetnames:
                sheets_to_process = [sheet_name]
            else:
                sheets_to_process = workbook.sheetnames[:3]  # First 3 sheets
            
            results = []
            for sheet in sheets_to_process:
                worksheet = workbook[sheet]
                
                if analysis_type == "summary":
                    # Basic summary
                    max_row = worksheet.max_row
                    max_col = worksheet.max_column
                    
                    summary = f"Sheet: {sheet}\n"
                    summary += f"Dimensions: {max_row} rows x {max_col} columns\n"
                    
                    # Sample first few rows
                    sample_data = []
                    for row in worksheet.iter_rows(min_row=1, max_row=5, min_col=1, max_col=5):
                        row_data = [str(cell.value) if cell.value is not None else "" for cell in row]
                        sample_data.append("\t".join(row_data))
                    
                    summary += "Sample data (first 5x5):\n" + "\n".join(sample_data)
                    results.append(summary)
            
            workbook.close()
            return "Excel Analysis:\n\n" + "\n\n".join(results)
            
        except Exception as e:
            return f"Error processing Excel: {str(e)}"


class ImageAnalyzerTool(Tool):
    """
    Basic image analysis tool
    """
    
    name = "image_analyzer"
    description = "Analyze images and extract basic information"
    
    inputs = {
        "file_path": {
            "type": "string",
            "description": "Path to image file",
            "required": True,
        },
        "analysis_type": {
            "type": "string",
            "description": "Type of analysis: basic, detailed, text",
            "default": "basic",
            "nullable": True,
        }
    }
    
    output_type = "string"
    
    def forward(self, file_path: str, analysis_type: str = "basic") -> str:
        """
        Analyze image file
        """
        try:
            if not os.path.exists(file_path):
                return f"Image file not found: {file_path}"
            
            with Image.open(file_path) as img:
                width, height = img.size
                format_info = img.format
                mode = img.mode
                
                if hasattr(img, 'info'):
                    metadata = img.info
                else:
                    metadata = {}
                
                result = f"Image Analysis:\n"
                result += f"File: {file_path}\n"
                result += f"Dimensions: {width} x {height} pixels\n"
                result += f"Format: {format_info}\n"
                result += f"Color Mode: {mode}\n"
                
                if analysis_type == "detailed":
                    result += f"Metadata: {metadata}\n"
                    result += f"File Size: {os.path.getsize(file_path)} bytes\n"
                
                if analysis_type == "text":
                    result += "\nNote: OCR/text extraction would require additional libraries"
                
                return result
                
        except Exception as e:
            return f"Error analyzing image: {str(e)}"