# Tools and Knowledge: Capability Extension Guide

This reference provides comprehensive documentation for extending agent capabilities through Tools and Knowledge in CrewAI.

## Tools: Active Capabilities

Tools give agents the ability to interact with external systems, process data, and execute actions beyond text generation.

### Tool Categories

| Category | Purpose | Examples |
|----------|---------|----------|
| **Search & Research** | Web search, data retrieval | SerperDevTool, FirecrawlSearchTool |
| **File Operations** | Read, write, process files | FileReadTool, FileWriterTool, DirectoryReadTool |
| **Web Scraping** | Extract web content | ScrapeWebsiteTool, FirecrawlScrapeWebsiteTool |
| **Code Execution** | Run and analyze code | CodeInterpreterTool, CodeDocsSearchTool |
| **RAG & Embeddings** | Semantic search | RagTool, PGSearchTool |
| **Document Processing** | PDF, DOCX, etc. | PDFSearchTool, DOCXSearchTool |
| **External APIs** | Third-party integrations | GithubSearchTool, YoutubeChannelSearchTool |

---

## Built-in Tools (crewai_tools)

### Installation

```bash
pip install crewai-tools
```

### Search Tools

#### SerperDevTool
Web search via Serper API.

```python
from crewai_tools import SerperDevTool

search = SerperDevTool()

agent = Agent(
    role="Researcher",
    tools=[search],
    ...
)
```

**Required:** `SERPER_API_KEY` environment variable.

#### FirecrawlSearchTool
Advanced web search and crawling.

```python
from crewai_tools import FirecrawlSearchTool

firecrawl = FirecrawlSearchTool()
```

**Required:** `FIRECRAWL_API_KEY` environment variable.

### File Tools

#### FileReadTool
Read file contents with optional encoding.

```python
from crewai_tools import FileReadTool

# Read any file
reader = FileReadTool()

# Read specific file
reader = FileReadTool(file_path="./data/report.txt")
```

#### FileWriterTool
Write content to files.

```python
from crewai_tools import FileWriterTool

writer = FileWriterTool()

# Agent can write: writer.run(filename="output.txt", content="...")
```

#### DirectoryReadTool
List and explore directory contents.

```python
from crewai_tools import DirectoryReadTool

# Explore any directory
dir_tool = DirectoryReadTool()

# Explore specific directory
dir_tool = DirectoryReadTool(directory="./documents/")
```

### Web Scraping Tools

#### ScrapeWebsiteTool
Extract content from web pages.

```python
from crewai_tools import ScrapeWebsiteTool

scraper = ScrapeWebsiteTool()

# Or for specific URL
scraper = ScrapeWebsiteTool(website_url="https://example.com")
```

#### FirecrawlScrapeWebsiteTool
Advanced scraping with JavaScript rendering.

```python
from crewai_tools import FirecrawlScrapeWebsiteTool

firecrawl_scraper = FirecrawlScrapeWebsiteTool()
```

### RAG Tools

#### RagTool
Semantic search over documents using embeddings.

```python
from crewai_tools import RagTool

rag = RagTool(source="./documents/")

agent = Agent(
    role="Knowledge Expert",
    tools=[rag],
    ...
)
```

**Configuration:**
```python
rag = RagTool(
    source="./docs/",
    embedder={
        "provider": "openai",
        "config": {"model": "text-embedding-3-small"}
    }
)
```

### Document Search Tools

#### PDFSearchTool
Search within PDF documents.

```python
from crewai_tools import PDFSearchTool

pdf_search = PDFSearchTool(pdf="./reports/annual.pdf")
```

#### DOCXSearchTool
Search within Word documents.

```python
from crewai_tools import DOCXSearchTool

docx_search = DOCXSearchTool(docx="./documents/contract.docx")
```

### Code Tools

#### CodeInterpreterTool
Execute Python code safely in sandbox.

```python
from crewai_tools import CodeInterpreterTool

code_exec = CodeInterpreterTool()

agent = Agent(
    role="Data Analyst",
    tools=[code_exec],
    ...
)
```

**Warning:** Use with caution. Consider security implications.

#### CodeDocsSearchTool
Search code documentation.

```python
from crewai_tools import CodeDocsSearchTool

docs_search = CodeDocsSearchTool(docs_url="https://docs.python.org")
```

---

## Custom Tools

### Method 1: @tool Decorator (Simple)

For quick, stateless tools:

```python
from crewai.tools import tool

@tool("Calculator")
def calculator(expression: str) -> str:
    """
    Evaluate a mathematical expression.

    Args:
        expression: Mathematical expression to evaluate (e.g., "2 + 2")

    Returns:
        The result of the calculation
    """
    try:
        result = eval(expression)
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"

# Use in agent
agent = Agent(
    role="Math Helper",
    tools=[calculator],
    ...
)
```

**Key Points:**
- Docstring becomes tool description (critical for LLM understanding)
- Type hints define parameter types
- Function name or first argument becomes tool name

### Method 2: BaseTool Class (Advanced)

For complex tools with state, caching, or validation:

```python
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type

class DatabaseQueryInput(BaseModel):
    """Input schema for database query tool."""
    query: str = Field(..., description="SQL query to execute")
    database: str = Field(default="main", description="Database name")

class DatabaseQueryTool(BaseTool):
    name: str = "database_query"
    description: str = "Execute SQL queries against the database"
    args_schema: Type[BaseModel] = DatabaseQueryInput

    def __init__(self, connection_string: str):
        super().__init__()
        self.connection_string = connection_string
        self._connection = None

    def _run(self, query: str, database: str = "main") -> str:
        """Execute the database query."""
        # Implementation here
        return f"Query executed: {query}"

# Instantiate with configuration
db_tool = DatabaseQueryTool(connection_string="postgresql://...")

agent = Agent(
    role="Data Analyst",
    tools=[db_tool],
    ...
)
```

**Key Points:**
- `name`: Tool identifier
- `description`: What the tool does (LLM reads this)
- `args_schema`: Pydantic model for input validation
- `_run()`: The actual implementation

### Method 3: StructuredTool (Functional + Schema)

Middle ground between decorator and class:

```python
from crewai.tools import StructuredTool
from pydantic import BaseModel, Field

class WeatherInput(BaseModel):
    city: str = Field(..., description="City name for weather lookup")
    units: str = Field(default="celsius", description="Temperature units")

def get_weather(city: str, units: str = "celsius") -> str:
    """Get current weather for a city."""
    # Implementation
    return f"Weather in {city}: 22°{units[0].upper()}"

weather_tool = StructuredTool.from_function(
    func=get_weather,
    name="Weather Lookup",
    description="Get current weather for any city",
    args_schema=WeatherInput
)
```

---

## Tool Best Practices

### 1. Clear Descriptions

The description is what the LLM uses to decide when to use the tool.

**Bad:**
```python
@tool("API Tool")
def api_call(data: str) -> str:
    """Call API."""
    ...
```

**Good:**
```python
@tool("Customer API")
def get_customer(customer_id: str) -> str:
    """
    Retrieve customer information from the CRM system.

    Use this tool when you need to look up customer details like
    name, email, purchase history, or account status.

    Args:
        customer_id: The unique customer identifier (e.g., "CUST-12345")

    Returns:
        JSON string with customer data including name, email, and status
    """
    ...
```

### 2. Specific Parameter Types

```python
# Bad: Vague types
def process(data: str) -> str:
    ...

# Good: Specific types with descriptions
class ProcessInput(BaseModel):
    data_type: Literal["json", "csv", "xml"] = Field(
        description="Format of input data"
    )
    content: str = Field(
        description="The actual data content to process"
    )
    validate: bool = Field(
        default=True,
        description="Whether to validate data before processing"
    )
```

### 3. Error Handling

```python
@tool("Safe Calculator")
def safe_calc(expression: str) -> str:
    """
    Safely evaluate mathematical expressions.
    Returns error message if expression is invalid.
    """
    try:
        # Sanitize input
        allowed = set("0123456789+-*/.()")
        if not all(c in allowed for c in expression.replace(" ", "")):
            return "Error: Expression contains invalid characters"

        result = eval(expression)
        return f"Result: {result}"
    except ZeroDivisionError:
        return "Error: Division by zero"
    except Exception as e:
        return f"Error: Could not evaluate expression - {str(e)}"
```

### 4. Task-Specific Tools

```python
# Agent-level tools (available for all tasks)
researcher = Agent(
    role="Researcher",
    tools=[SerperDevTool(), ScrapeWebsiteTool()],
    ...
)

# Task-level tools (only for this task)
specific_task = Task(
    description="Search only in academic sources...",
    tools=[AcademicSearchTool()],  # Overrides agent tools
    agent=researcher,
    ...
)
```

---

## Knowledge: Passive Reference

Knowledge provides agents with domain-specific information they can reference without actively searching.

### Knowledge vs RAG Tools

| Aspect | Knowledge | RAG Tools |
|--------|-----------|-----------|
| **Type** | Passive reference | Active search |
| **Use Case** | Background context | Large document search |
| **Loading** | Pre-loaded at start | Queried on demand |
| **Size** | Small-medium datasets | Any size |
| **Best For** | Guidelines, schemas, policies | Document repositories |

### Knowledge Sources

#### TextFileKnowledgeSource
Load text files as knowledge.

```python
from crewai.knowledge.source import TextFileKnowledgeSource

knowledge = TextFileKnowledgeSource(
    file_paths=["context.txt", "guidelines.md"]
)

agent = Agent(
    role="Expert",
    knowledge_sources=[knowledge],
    ...
)
```

#### PDFKnowledgeSource
Load PDF documents.

```python
from crewai.knowledge.source import PDFKnowledgeSource

pdf_knowledge = PDFKnowledgeSource(
    file_paths=["manual.pdf", "handbook.pdf"]
)
```

#### CSVKnowledgeSource
Load structured CSV data.

```python
from crewai.knowledge.source import CSVKnowledgeSource

csv_knowledge = CSVKnowledgeSource(
    file_paths=["products.csv", "pricing.csv"]
)
```

#### JSONKnowledgeSource
Load JSON data.

```python
from crewai.knowledge.source import JSONKnowledgeSource

json_knowledge = JSONKnowledgeSource(
    file_paths=["config.json", "schema.json"]
)
```

#### StringKnowledgeSource
Load knowledge from strings directly.

```python
from crewai.knowledge.source import StringKnowledgeSource

string_knowledge = StringKnowledgeSource(
    content="Company policy: All reports must be reviewed before publication..."
)
```

### Crew-Level Knowledge

Apply knowledge to entire crew:

```python
from crewai import Crew, Knowledge
from crewai.knowledge.source import TextFileKnowledgeSource

company_docs = TextFileKnowledgeSource(
    file_paths=["company_guidelines.md", "brand_voice.md"]
)

crew = Crew(
    agents=[writer, editor],
    tasks=[...],
    knowledge=Knowledge(sources=[company_docs]),
    ...
)
```

### Knowledge Configuration

```python
from crewai import Knowledge

knowledge = Knowledge(
    sources=[text_source, pdf_source],
    embedder={
        "provider": "openai",
        "config": {
            "model": "text-embedding-3-small"
        }
    },
    collection_name="company_knowledge"
)
```

---

## Embedder Configuration

Both Tools and Knowledge use embedders for semantic search.

### Supported Providers

```python
# OpenAI (default)
embedder = {
    "provider": "openai",
    "config": {"model": "text-embedding-3-small"}
}

# Azure OpenAI
embedder = {
    "provider": "azure",
    "config": {
        "model": "text-embedding-ada-002",
        "deployment_name": "your-deployment"
    }
}

# Google AI
embedder = {
    "provider": "google",
    "config": {"model": "models/embedding-001"}
}

# Cohere
embedder = {
    "provider": "cohere",
    "config": {"model": "embed-english-v3.0"}
}

# Ollama (local)
embedder = {
    "provider": "ollama",
    "config": {"model": "nomic-embed-text"}
}

# HuggingFace
embedder = {
    "provider": "huggingface",
    "config": {"model": "sentence-transformers/all-MiniLM-L6-v2"}
}
```

---

## Integration Patterns

### Pattern 1: Research Agent with Multiple Tools

```python
from crewai_tools import SerperDevTool, ScrapeWebsiteTool, FileReadTool

researcher = Agent(
    role="Research Analyst",
    goal="Find comprehensive information on any topic",
    backstory="Expert researcher with access to multiple data sources",
    tools=[
        SerperDevTool(),      # Web search
        ScrapeWebsiteTool(),  # Page content
        FileReadTool()        # Local files
    ],
    verbose=True
)
```

### Pattern 2: Knowledge-Augmented Agent

```python
from crewai.knowledge.source import TextFileKnowledgeSource

company_knowledge = TextFileKnowledgeSource(
    file_paths=["guidelines.md", "templates.md", "policies.md"]
)

writer = Agent(
    role="Content Writer",
    goal="Create content that adheres to company standards",
    backstory="Experienced writer familiar with company voice",
    knowledge_sources=[company_knowledge]  # Background context
)
```

### Pattern 3: RAG for Large Document Sets

```python
from crewai_tools import RagTool

document_rag = RagTool(
    source="./large_document_repository/",
    embedder={
        "provider": "openai",
        "config": {"model": "text-embedding-3-small"}
    }
)

analyst = Agent(
    role="Document Analyst",
    goal="Answer questions from document repository",
    backstory="Expert at finding relevant information",
    tools=[document_rag]  # Active search capability
)
```

### Pattern 4: Custom Tool with External API

```python
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import requests

class SlackMessageInput(BaseModel):
    channel: str = Field(..., description="Slack channel ID or name")
    message: str = Field(..., description="Message content to send")

class SlackNotificationTool(BaseTool):
    name: str = "slack_notify"
    description: str = "Send notifications to Slack channels"
    args_schema: type[BaseModel] = SlackMessageInput

    def __init__(self, webhook_url: str):
        super().__init__()
        self.webhook_url = webhook_url

    def _run(self, channel: str, message: str) -> str:
        response = requests.post(
            self.webhook_url,
            json={"channel": channel, "text": message}
        )
        if response.ok:
            return f"Message sent to {channel}"
        return f"Failed to send: {response.status_code}"

# Use
slack = SlackNotificationTool(webhook_url="https://hooks.slack.com/...")
coordinator = Agent(role="Coordinator", tools=[slack], ...)
```

---

## Best Practices Summary

### Tools
1. **Clear descriptions** - LLM decides usage based on description
2. **Type hints** - Define expected input/output types
3. **Error handling** - Return meaningful error messages
4. **Scope appropriately** - Agent-level vs task-level tools
5. **Security** - Validate inputs, especially for code execution

### Knowledge
1. **Right source type** - Match source type to data format
2. **Appropriate size** - Use RAG tools for large datasets
3. **Relevance** - Only include relevant context
4. **Update strategy** - Keep knowledge sources current

### General
1. **Start minimal** - Add tools/knowledge as needed
2. **Test independently** - Verify tools work before integrating
3. **Monitor usage** - Check if tools are being used appropriately
4. **Document** - Clear descriptions and examples
