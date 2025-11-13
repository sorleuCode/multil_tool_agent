# Hugging Face Agent Course - Final Project

## 🎯 GAIA Benchmark Multi-Agent System

This project implements a multi-agent system using **smolagents** framework to tackle the GAIA benchmark challenges, following Hugging Face's winning strategy that achieved **44.2% accuracy**.

### 🏆 Project Overview

**Framework**: `smolagents` (Hugging Face's recommended framework)  
**Target**: 30%+ accuracy on GAIA benchmark  
**Strategy**: Multi-agent coordination with specialized roles  
**Approach**: Code-centric actions with regular planning intervals

### 🚀 Key Features

- **Multi-Agent Architecture**: Manager + Specialized agents
- **Code-Based Actions**: 30% more efficient than JSON
- **Strategic Planning**: Regular planning intervals (every 2-5 steps)
- **Comprehensive Tools**: Web search, file processing, multi-modal analysis
- **GAIA Optimization**: Specifically designed for benchmark challenges

### 📋 System Architecture

```
ManagerAgent (Coordination)
├── WebSearchAgent (Internet research)
└── FileAnalysisAgent (Document processing)
```

### 🛠️ Core Components

#### 1. Manager Agent (`agents/manager_agent.py`)
- **Role**: High-level task coordination
- **Planning Interval**: Every 2 steps
- **Capabilities**: Task analysis, agent delegation, result synthesis

#### 2. Web Search Agent (`agents/web_search_agent.py`)
- **Role**: Internet research and information gathering
- **Planning Interval**: Every 5 steps
- **Tools**: DuckDuckGo search, web browser, page analysis

#### 3. Base Agent (`agents/base_agent.py`)
- **Role**: Common functionality for all agents
- **Features**: Error handling, tool management, execution tracking

### 🔧 Tools Available

#### Web Tools (`tools/web_tools.py`)
- `DuckDuckGoSearchTool`: Web search functionality
- `VisitWebTool`: Webpage content extraction
- `FindInPageTool`: Text search within pages
- `WebBrowserTool`: Comprehensive web browsing

#### File Tools (`tools/file_tools.py`)
- `FileInspectorTool`: Multi-format file processing
- `PDFProcessorTool`: Advanced PDF analysis
- `ExcelProcessorTool`: Spreadsheet data extraction
- `ImageAnalyzerTool`: Image information extraction

### 🚀 Quick Start

#### 1. Installation

```bash
# Install dependencies
pip install -r requirements_new.txt

# Set up environment variables
export OPENAI_API_KEY="your-api-key-here"
```

#### 2. Basic Usage

```python
from main_smolagents import GAIAAgentSystem

# Initialize the system
gaia_system = GAIAAgentSystem()

# Solve a challenge
result = gaia_system.solve_challenge("What is the current stock price of Apple?")

# Check results
print(f"Success: {result['success']}")
print(f"Result: {result['final_result']}")
```

#### 3. Evaluation

```python
# Evaluate on multiple questions
questions = ["Question 1", "Question 2", "Question 3"]
evaluation = gaia_system.evaluate_on_gaia_subset(questions)

print(f"Accuracy: {evaluation['accuracy']:.1%}")
print(f"Target met: {evaluation['target_met']}")
```

### 📊 Configuration

All configuration is managed through `config.py`:

```python
# Key settings
LLM_CONFIG = {
    "model_name": "gpt-4o-mini",
    "temperature": 0.7,
}

AGENT_CONFIG = {
    "planning_interval": 2,  # Plan every N steps
    "max_iterations": 50,
}

GAIA_CONFIG = {
    "target_score": 0.30,  # 30% minimum requirement
}
```

### 🎯 GAIA Benchmark Strategy

Based on Hugging Face's winning approach:

1. **Multi-Agent Coordination**: Specialized agents for different task types
2. **Code-Based Actions**: More efficient than JSON (30% fewer steps)
3. **Regular Planning**: Strategic planning every 2-5 steps
4. **Fact Summarization**: Maintains running summary of discoveries
5. **Tool Integration**: Comprehensive web + file processing capabilities

### 📈 Performance Optimization

- **Planning Intervals**: Optimized for different agent types
- **Search Strategies**: Multiple search approaches (direct, multi-step, exploratory)
- **Error Handling**: Robust error recovery and fallback mechanisms
- **Context Management**: Efficient context handling to prevent overflow

### 🔍 Example Challenges

The system can handle various GAIA-style challenges:

```python
# Multi-modal questions
"Which fruits are shown in the 2008 painting 'Embroidery from Uzbekistan'?"

# Research questions  
"What are the main ingredients in traditional Japanese miso soup?"

# Current information
"What is the current stock price of Apple Inc.?"
```

### 📚 Documentation

- **Framework**: Built on `smolagents` (Hugging Face's framework)
- **Course**: Based on Hugging Face Agent Course curriculum
- **Strategy**: Modeled after winning GAIA benchmark solution (44.2% accuracy)

### 🤝 Contributing

This project follows the Hugging Face Agent Course guidelines:
- Uses recommended `smolagents` framework
- Implements course best practices
- Designed for educational purposes
- Optimized for GAIA benchmark success

### 📄 License

This project is part of the Hugging Face Agent Course final assignment.

---

**Ready to achieve 30%+ on GAIA benchmark!** 🚀

For more information, refer to the Hugging Face Agent Course documentation and the comprehensive analysis in `huggingface_agent_course_analysis.md`.