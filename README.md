# Smart Enterprise Copilot

> **Production-Grade Multi-Agent AI System for Enterprise Data Querying**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![LangChain](https://img.shields.io/badge/LangChain-0.3.x-green.svg)](https://python.langchain.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-red.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## 📖 Table of Contents

- [Overview](#overview)
- [High-Level Architecture](#high-level-architecture)
- [System Components](#system-components)
- [Data Flow](#data-flow)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Evaluation & Monitoring](#evaluation--monitoring)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

**Smart Enterprise Copilot** is an intelligent, production-ready AI system that enables natural language querying of both **structured** (SQL databases) and **unstructured** (documents, PDFs) enterprise data. The system uses a sophisticated multi-agent architecture powered by **LangGraph** to dynamically route queries to the appropriate data source.

### What Makes It Special?

- 🤖 **Multi-Agent Architecture**: Intelligent routing between SQL and RAG agents
- 🛡️ **Production-Ready**: Built-in guardrails, validation, error handling
- 🔍 **Hybrid Query Support**: Combine structured and unstructured data
- 📊 **Enterprise-Grade**: Schema discovery, query validation, security checks
- 🎯 **Observability**: Comprehensive logging, tracing, and evaluation
- ⚡ **High Performance**: FAISS vector store, optimized retrieval

---

## 🏗️ High-Level Architecture

The Smart Enterprise Copilot follows a **layered, multi-agent architecture** with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────────────┐
│                         PRESENTATION LAYER                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────────────┐              ┌──────────────────────┐    │
│  │  Streamlit Frontend │              │   FastAPI Backend    │    │
│  │     (app.py)        │─────HTTP────▶│     (main.py)        │    │
│  │   Port: 8501        │              │    Port: 8000        │    │
│  └─────────────────────┘              └──────────┬───────────┘    │
│                                                   │                 │
└───────────────────────────────────────────────────┼─────────────────┘
                                                    │
                                                    │ JSON API
                                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       ORCHESTRATION LAYER                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│              ┌───────────────────────────────────┐                 │
│              │   LangGraph Workflow Engine       │                 │
│              │   (core/handlers/__init__.py)     │                 │
│              └───────────────┬───────────────────┘                 │
│                              │                                      │
│                  ┌───────────┴───────────┐                         │
│                  ▼                       ▼                          │
│          ┌──────────────┐       ┌──────────────┐                  │
│          │  Guardrail   │       │   Router     │                  │
│          │    Node      │──────▶│    Node      │                  │
│          └──────────────┘       └──────┬───────┘                  │
│                                         │                           │
│                    ┌────────────────────┼────────────────────┐    │
│                    │                    │                     │    │
│                    ▼                    ▼                     ▼    │
│           ┌─────────────┐     ┌─────────────┐     ┌──────────────┐│
│           │  SQL Node   │     │  RAG Node   │     │ Hybrid Node  ││
│           └──────┬──────┘     └──────┬──────┘     └──────┬───────┘│
│                  │                    │                    │        │
│                  └────────────────────┼────────────────────┘        │
│                                       ▼                              │
│                              ┌──────────────┐                       │
│                              │   Finalize   │                       │
│                              │     Node     │                       │
│                              └──────────────┘                       │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    ▼                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          AGENT LAYER                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────────────────────┐  ┌─────────────────────────────┐│
│  │   Enterprise SQL Agent       │  │   Enterprise RAG Agent      ││
│  │  (enterprise_sql_agent.py)   │  │   (rag_pipeline.py)         ││
│  ├──────────────────────────────┤  ├─────────────────────────────┤│
│  │ • Dynamic Schema Extraction  │  │ • Multi-Document Ingestion  ││
│  │ • SQL Generation (LLM)       │  │ • Text + PDF Support        ││
│  │ • Query Validation           │  │ • Recursive Chunking        ││
│  │ • Table/Column Discovery     │  │ • OpenAI Embeddings         ││
│  │ • SQL Parsing (sqlparse)     │  │ • FAISS Vector Store        ││
│  │ • LIMIT Enforcement          │  │ • Semantic Retrieval        ││
│  │ • Retry Logic                │  │ • Context Ranking           ││
│  │ • Security Guardrails        │  │ • Source Citations          ││
│  └───────────┬──────────────────┘  └──────────┬──────────────────┘│
│              │                                 │                   │
└──────────────┼─────────────────────────────────┼───────────────────┘
               ▼                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         DATA LAYER                                  │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────────────┐           ┌──────────────────────────┐  │
│  │   SQL Database       │           │   Vector Store (FAISS)   │  │
│  ├──────────────────────┤           ├──────────────────────────┤  │
│  │ • SQLite/PostgreSQL  │           │ • Document Embeddings    │  │
│  │ • Structured Data    │           │ • Similarity Search      │  │
│  │ • Tables & Relations │           │ • Persistent Index       │  │
│  │ • Transactional      │           │ • Fast Retrieval         │  │
│  └──────────────────────┘           └──────────────────────────┘  │
│                                                                     │
│  ┌──────────────────────┐                                          │
│  │   Document Store     │                                          │
│  ├──────────────────────┤                                          │
│  │ • PDFs, Text Files   │                                          │
│  │ • Business Reports   │                                          │
│  │ • Unstructured Data  │                                          │
│  └──────────────────────┘                                          │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                   CROSS-CUTTING CONCERNS                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  🔍 Observability          📊 Evaluation           🛡️ Security     │
│  • Langfuse Tracing       • RAGAS Metrics         • Query Validation│
│  • Structured Logging     • Faithfulness         • SQL Parsing     │
│  • Performance Metrics    • Answer Relevancy     • Guardrails      │
│  • Error Tracking         • Context Precision    • Access Control  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🧩 System Components

### 1. **Presentation Layer**

#### FastAPI Backend (`main.py`)
- RESTful API endpoint (`/query`)
- CORS middleware for frontend communication
- Request/response validation with Pydantic
- Async request handling
- OpenAPI documentation (Swagger UI)

#### Streamlit Frontend (`app.py`)
- Interactive chat interface
- Session state management
- Real-time response rendering
- User-friendly UI components

---

### 2. **Orchestration Layer (LangGraph Workflow)**

The heart of the system is a **stateful, graph-based workflow** powered by **LangGraph**:

#### **Workflow Nodes:**

##### 🛡️ **Guardrail Node**
```python
Purpose: Off-topic query detection
Input: User question
Output: Approved state or rejection message
Logic: LLM-based classification (enterprise-related?)
```

##### 🧭 **Router Node**
```python
Purpose: Intelligent query routing
Input: User question
Output: Route decision (SQL/RAG/Hybrid)
Logic: LLM analyzes query intent
       - Structured data query? → SQL
       - Document search/summary? → RAG
       - Combination? → Hybrid
```

##### 🗄️ **SQL Node**
```python
Purpose: Execute structured data queries
Agent: EnterpriseSQLAgent
Actions:
  1. Extract database schema
  2. Generate SQL with LLM
  3. Validate query (parsing, security)
  4. Enforce LIMIT clause
  5. Execute with retry logic
Output: Query results + generated SQL
```

##### 📚 **RAG Node**
```python
Purpose: Retrieve from unstructured documents
Agent: EnterpriseRAG
Actions:
  1. Load and chunk documents
  2. Generate embeddings
  3. Semantic similarity search
  4. Retrieve top-k contexts
  5. Generate answer with citations
Output: Answer + source documents
```

##### 🔀 **Hybrid Node**
```python
Purpose: Combine SQL + RAG results
Actions:
  1. Execute SQL agent
  2. Execute RAG agent
  3. Merge responses
Output: Combined structured + unstructured data
```

##### ✅ **Finalize Node**
```python
Purpose: Format and validate response
Actions:
  1. Ensure response exists
  2. Apply output formatting
  3. Add fallback handling
Output: Final structured response
```

---

### 3. **Agent Layer**

#### 🗄️ **Enterprise SQL Agent** (`enterprise_sql_agent.py`)

**Capabilities:**
- **Dynamic Schema Discovery**: Auto-extracts tables and columns
- **SQL Generation**: Uses LLM (GPT-4) to write queries
- **Multi-Layer Validation**:
  - ✅ SQL Parsing (sqlparse)
  - ✅ Forbidden keyword detection (DROP, DELETE, etc.)
  - ✅ Table authorization check
  - ✅ Column authorization check
- **Safety Enforcement**: Automatic LIMIT clause injection
- **Error Recovery**: Retry logic with LLM-corrected queries
- **Observability**: Langfuse tracing for every query

**Security Features:**
- Only SELECT queries allowed
- Whitelist-based table/column access
- SQL injection prevention
- Query timeout protection

**Example Flow:**
```
User: "What's the total sales in Q1 2024?"
  ↓
1. Extract schema → [sales table: id, amount, quarter, year]
2. Generate SQL → "SELECT SUM(amount) FROM sales WHERE quarter='Q1' AND year=2024"
3. Validate → ✅ SELECT only, valid table, valid columns
4. Enforce LIMIT → Not needed (aggregation)
5. Execute → $1,234,567
6. Return → {"source": "SQL", "result": "$1,234,567", "query": "..."}
```

---

#### 📚 **Enterprise RAG Agent** (`rag_pipeline.py`)

**Capabilities:**
- **Multi-Format Support**: PDF, TXT, DOCX
- **Intelligent Chunking**: RecursiveCharacterTextSplitter (400 chars, 50 overlap)
- **OpenAI Embeddings**: State-of-the-art semantic representation
- **FAISS Vector Store**: High-performance similarity search
- **Configurable Retrieval**: Top-K selection (default: 5)
- **Custom Prompts**: Tailored for enterprise context
- **Source Attribution**: Tracks document origins
- **Observability**: Langfuse tracing

**Processing Pipeline:**
```
Documents (reports/*.txt, *.pdf)
  ↓
1. Load → PyPDFLoader, TextLoader
  ↓
2. Split → RecursiveCharacterTextSplitter
  ↓
3. Embed → OpenAIEmbeddings (text-embedding-ada-002)
  ↓
4. Index → FAISS.from_documents()
  ↓
5. Store → Persistent vector index
```

**Query Pipeline:**
```
User: "Summarize Q1 2025 performance"
  ↓
1. Embed Query → OpenAI embedding vector
  ↓
2. Similarity Search → FAISS retrieves top-5 chunks
  ↓
3. Rank Contexts → Relevance scoring
  ↓
4. Generate Answer → LLM with context
  ↓
5. Add Citations → Source file names
  ↓
6. Return → {"source": "RAG", "answer": "...", "citations": [...]}
```

---

### 4. **Data Layer**

#### SQL Database
- **Supported**: SQLite (dev), PostgreSQL (prod)
- **Features**: ACID compliance, relational integrity
- **Access**: SQLAlchemy ORM + raw SQL

#### Vector Store (FAISS)
- **Type**: Facebook AI Similarity Search
- **Storage**: Persistent local index
- **Speed**: O(log n) approximate nearest neighbor
- **Scalability**: Handles millions of vectors

#### Document Store
- **Location**: `reports/` directory
- **Formats**: .txt, .pdf, .docx
- **Organization**: Flat structure, metadata in filenames

---

## 🔄 Data Flow

### End-to-End Query Flow

```
┌─────────┐
│  User   │
│ Question│
└────┬────┘
     │
     ▼
┌──────────────────────┐
│  Streamlit Frontend  │
│  HTTP POST Request   │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   FastAPI Backend    │
│  /query endpoint     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│      LangGraph Workflow Execution        │
├──────────────────────────────────────────┤
│                                          │
│  1. Guardrail Check                     │
│     └─ Is query enterprise-related?     │
│        • YES → Continue                  │
│        • NO → Reject with message       │
│                                          │
│  2. Dynamic Router                       │
│     └─ LLM analyzes query intent        │
│        • "total sales" → SQL            │
│        • "summarize report" → RAG       │
│        • "sales + insights" → Hybrid   │
│                                          │
│  3. Agent Execution                      │
│     ┌──────────┐  ┌──────────┐         │
│     │ SQL Node │  │ RAG Node │         │
│     └────┬─────┘  └────┬─────┘         │
│          │             │                │
│          ▼             ▼                │
│     [Database]    [Vector Store]       │
│          │             │                │
│          └──────┬──────┘                │
│                 ▼                       │
│  4. Finalize Response                   │
│     └─ Format, validate, fallback      │
│                                          │
└──────────────┬───────────────────────────┘
               │
               ▼
       ┌──────────────┐
       │   Response   │
       │   (JSON)     │
       └──────┬───────┘
              │
              ▼
       ┌─────────────┐
       │  Frontend   │
       │  Renders    │
       └─────────────┘
```

---

## ✨ Key Features

### 🎯 **Intelligent Query Routing**
- LLM-powered intent classification
- Context-aware decision making
- Support for multi-modal queries (SQL + RAG)

### 🛡️ **Production-Grade Security**
- SQL injection prevention
- Query validation and sanitization
- Access control for tables/columns
- Guardrails for off-topic queries

### 📊 **Comprehensive Observability**
- **Langfuse Integration**: Trace every LLM call
- **Structured Logging**: JSON format, log levels
- **Performance Metrics**: Latency, token usage
- **Error Tracking**: Full exception context

### 🎓 **Built-in Evaluation**
- **RAGAS Metrics**:
  - Faithfulness (answer grounded in context)
  - Answer Relevancy (addresses the question)
  - Context Precision (retrieval quality)
- Dataset-based testing framework

### 🔧 **Enterprise Features**
- Dynamic schema discovery (no hardcoded tables)
- Multi-document support (PDF, TXT)
- Configurable retrieval parameters
- Retry logic with error recovery
- Persistent vector index

### ⚡ **Performance Optimization**
- FAISS for sub-millisecond similarity search
- Connection pooling for database
- Caching of embeddings
- Async API endpoints

---

## 🛠️ Technology Stack

### **Core Framework**
- **LangChain 0.3.x**: LLM orchestration, chains, agents
- **LangGraph 0.2.x**: Stateful workflow engine
- **OpenAI GPT-4**: Language model for generation

### **Backend**
- **FastAPI**: Modern async web framework
- **Uvicorn**: ASGI server
- **Pydantic**: Data validation

### **Frontend**
- **Streamlit**: Interactive web UI

### **Data & Storage**
- **SQLAlchemy**: SQL ORM and query builder
- **FAISS**: Vector similarity search
- **SQLite/PostgreSQL**: Relational database

### **Document Processing**
- **PyPDF**: PDF parsing
- **LangChain Text Splitters**: Intelligent chunking

### **Observability & Evaluation**
- **Langfuse**: LLM tracing and monitoring
- **RAGAS**: RAG evaluation framework
- **Python Logging**: Structured logs (JSON)

### **Utilities**
- **sqlparse**: SQL parsing and validation
- **python-dotenv**: Environment management
- **colorlog**: Enhanced console logging

---

## 🚀 Installation

### Prerequisites
- Python 3.11 or higher
- OpenAI API key
- 4GB+ RAM (for FAISS)

### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/smart-enterprise-copilot.git
cd smart-enterprise-copilot
```

### Step 2: Create Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Step 5: Initialize Database
```bash
python core/utils/initialise_db.py
```

### Step 6: Add Documents
```bash
# Place your documents in reports/ folder
cp your_documents/* reports/
```

---

## 🎮 Usage

### Option 1: Full Stack (Recommended)

**Terminal 1 - Start Backend:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Start Frontend:**
```bash
streamlit run app.py
```

**Access:**
- Frontend: http://localhost:8501
- API Docs: http://localhost:8000/docs

---

### Option 2: API Only

**Start Backend:**
```bash
uvicorn main:app --reload
```

**Test with cURL:**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the total sales?"}'
```

**Test with Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/query",
    json={"question": "Summarize Q1 2025 performance"}
)

print(response.json())
```

---

### Option 3: Direct Python Import

```python
from core.handlers import route_question

# Ask a question
result = route_question("What are the top 5 products by revenue?")

print(result)
# Output:
# {
#     "source": "SQL",
#     "query": "SELECT product_name, SUM(revenue) ...",
#     "result": [...]
# }
```

---

## ⚙️ Configuration

### Environment Variables (`.env`)

```env
# Required
OPENAI_API_KEY=sk-...

# Database
DATABASE_URL=sqlite:///./enterprise.db
# For PostgreSQL: postgresql://user:pass@localhost/dbname

# Model Configuration
MODEL_NAME=gpt-4
TEMPERATURE=0.7

# RAG Configuration
TOP_K=5
VECTOR_STORE_PATH=./data/faiss_index

# Application
APP_NAME=Smart Enterprise Copilot
ENVIRONMENT=development
DEBUG=False

# Observability (Optional)
LANGFUSE_PUBLIC_KEY=pk-...
LANGFUSE_SECRET_KEY=sk-...
LANGFUSE_HOST=https://cloud.langfuse.com
```

### Advanced Configuration

Edit `core/config/__init__.py` for fine-tuning:

```python
class Config:
    # Retrieval
    chunk_size: int = 400
    chunk_overlap: int = 50
    
    # SQL Safety
    max_query_limit: int = 1000
    query_timeout: int = 30
    
    # LLM
    max_tokens: int = 2000
    streaming: bool = False
```

---

## 📂 Project Structure

```
smart-enterprise-copilot/
│
├── 📄 main.py                          # FastAPI backend entrypoint
├── 📄 app.py                           # Streamlit frontend
├── 📄 requirements.txt                 # Python dependencies
├── 📄 .env                             # Environment variables
├── 📄 README.md                        # This file
├── 📄 QUICK_START.md                   # Quick setup guide
├── 📄 FIXES_SUMMARY.md                 # Technical fixes log
│
├── 📁 core/                            # Core application logic
│   │
│   ├── 📁 config/                      # Configuration management
│   │   └── __init__.py                 # Config class, env loading
│   │
│   ├── 📁 constants/                   # Application constants
│   │   └── __init__.py                 # Shared constants
│   │
│   ├── 📁 handlers/                    # Agent implementations
│   │   ├── __init__.py                 # LangGraph orchestrator
│   │   ├── enterprise_sql_agent.py     # SQL agent
│   │   └── rag_pipeline.py             # RAG agent
│   │
│   ├── 📁 models/                      # Data models
│   │   └── __init__.py                 # Pydantic models, TypedDict
│   │
│   ├── 📁 utils/                       # Utility functions
│   │   ├── common_utils.py             # Guardrail, router utils
│   │   └── initialise_db.py            # Database setup
│   │
│   ├── 📁 evaluation/                  # Evaluation & monitoring
│   │   ├── rag_evaluator.py            # RAGAS metrics
│   │   └── observability.py            # Langfuse setup
│   │
│   └── 📁 logger_config/               # Logging configuration
│       └── __init__.py                 # Logger setup
│
├── 📁 reports/                         # Document storage
│   ├── q1_2025.txt                     # Sample report
│   └── ...                             # Add your documents here
│
├── 📁 data/                            # Generated data
│   └── faiss_index/                    # Vector store persistence
│
└── 📁 logs/                            # Application logs
    └── app.log                         # JSON structured logs
```

---

## 📡 API Documentation

### POST `/query`

**Endpoint:** `http://localhost:8000/query`

**Request:**
```json
{
  "question": "What is the total revenue for Q1 2024?"
}
```

**Response (SQL):**
```json
{
  "source": "SQL",
  "query": "SELECT SUM(revenue) FROM sales WHERE quarter='Q1' AND year=2024 LIMIT 100",
  "result": "1234567.89"
}
```

**Response (RAG):**
```json
{
  "source": "RAG",
  "answer": "Q1 2025 showed strong performance with 15% growth...",
  "citations": [
    {"source": "reports/q1_2025.txt", "page": 1}
  ]
}
```

**Response (Hybrid):**
```json
{
  "structured": {
    "source": "SQL",
    "result": "..."
  },
  "unstructured": {
    "source": "RAG",
    "answer": "..."
  }
}
```

**Error Response:**
```json
{
  "source": "System",
  "error": "Database connection failed",
  "answer": "An error occurred while processing your request."
}
```

---

## 📊 Evaluation & Monitoring

### RAGAS Evaluation

```python
from core.evaluation.rag_evaluator import RAGEvaluator

evaluator = RAGEvaluator()

result = evaluator.evaluate_sample(
    question="What is the Q1 revenue?",
    answer="Q1 revenue was $1.2M",
    contexts=["Q1 2025 report shows..."],
    ground_truth="Revenue: $1.2M"
)

print(result)
# {
#   "faithfulness": 0.95,
#   "answer_relevancy": 0.92,
#   "context_precision": 0.88
# }
```

### Langfuse Monitoring

All LLM calls are automatically traced:
- View at: https://cloud.langfuse.com
- Metrics: latency, tokens, cost
- Debug: full prompt/response chains
- Analytics: usage trends, error rates

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup
```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
pytest tests/

# Format code
black .

# Lint
flake8 .
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LangChain**: For the amazing orchestration framework
- **OpenAI**: For GPT-4 and embeddings
- **FAISS**: For fast similarity search
- **FastAPI**: For the modern API framework
- **Streamlit**: For the easy-to-use UI

---

## 📧 Contact

For questions, issues, or suggestions:

- **Email**: your.email@company.com
- **GitHub Issues**: [Create an issue](https://github.com/yourusername/smart-enterprise-copilot/issues)
- **Documentation**: [Wiki](https://github.com/yourusername/smart-enterprise-copilot/wiki)

---

## 🗺️ Roadmap

### Q2 2026
- [ ] Multi-database support (MySQL, MongoDB)
- [ ] Advanced caching layer (Redis)
- [ ] User authentication and authorization
- [ ] Query history and favorites

### Q3 2026
- [ ] Real-time streaming responses
- [ ] Advanced hybrid fusion algorithms
- [ ] Custom fine-tuned models
- [ ] Slack/Teams integration

### Q4 2026
- [ ] Kubernetes deployment templates
- [ ] Multi-tenancy support
- [ ] Advanced analytics dashboard
- [ ] A/B testing framework

---

<div align="center">

**Built with ❤️ for Enterprise AI**

[![Star on GitHub](https://img.shields.io/github/stars/yourusername/smart-enterprise-copilot?style=social)](https://github.com/yourusername/smart-enterprise-copilot)

</div>

