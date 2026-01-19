# Deployment and CLI: Operations Guide

This reference covers CrewAI CLI commands and deployment options for production systems.

## CLI Installation and Setup

### Installation

```bash
pip install crewai
```

### Verify Installation

```bash
crewai --version
crewai --help
```

---

## Project Scaffolding

### Create New Crew

```bash
crewai create crew my_project
```

**Generated Structure:**
```
my_project/
├── src/my_project/
│   ├── __init__.py
│   ├── main.py           # Entry point
│   ├── crew.py           # Crew definition
│   └── config/
│       ├── agents.yaml   # Agent configurations
│       └── tasks.yaml    # Task configurations
├── tests/
├── pyproject.toml
└── README.md
```

### Create New Flow

```bash
crewai create flow my_flow_project
```

**Generated Structure:**
```
my_flow_project/
├── src/my_flow_project/
│   ├── __init__.py
│   ├── main.py           # Entry point
│   └── crews/
│       └── my_crew/
│           ├── crew.py
│           └── config/
│               ├── agents.yaml
│               └── tasks.yaml
├── tests/
├── pyproject.toml
└── README.md
```

### Create Options

```bash
# With custom router (for flows)
crewai create flow my_flow --router

# Skip poetry setup
crewai create crew my_crew --skip-poetry
```

---

## Running Crews and Flows

### Basic Execution

```bash
# Run the crew/flow
crewai run

# With specific inputs
crewai run --inputs '{"topic": "AI Agents"}'
```

### Run with Environment

```bash
# Development
CREWAI_ENV=development crewai run

# Production
CREWAI_ENV=production crewai run
```

### Programmatic Execution

```python
# main.py
from my_project.crew import MyCrew

def run():
    crew = MyCrew()
    result = crew.crew().kickoff(inputs={"topic": "AI"})
    print(result.raw)

if __name__ == "__main__":
    run()
```

---

## Training

### Train Agents with Human Feedback

```bash
# Run 5 training iterations
crewai train -n 5

# With specific inputs
crewai train -n 5 --inputs '{"topic": "AI"}'
```

**Training Process:**
1. Execute crew
2. Review output
3. Provide feedback (in terminal)
4. System incorporates feedback
5. Repeat for n iterations

### Training Best Practices

1. **Start with 3-5 iterations** - Balance time vs improvement
2. **Consistent feedback** - Use similar evaluation criteria
3. **Focus on failures** - Address common failure patterns
4. **Document improvements** - Track what feedback works

---

## Testing

### Run Tests

```bash
crewai test
```

**Test Output:**
```
Running crew tests...

Test 1: Research Task
  ✓ Completed in 45.2s
  ✓ Token usage: 2,340
  ✓ Output quality: Good

Test 2: Analysis Task
  ✓ Completed in 32.1s
  ✓ Token usage: 1,890
  ✓ Output quality: Excellent

Summary:
  Total time: 77.3s
  Total tokens: 4,230
  Success rate: 100%
```

### Custom Test Configuration

```python
# tests/test_crew.py
import pytest
from my_project.crew import MyCrew

def test_crew_execution():
    crew = MyCrew()
    result = crew.crew().kickoff(inputs={"topic": "Test"})

    assert result.raw is not None
    assert len(result.raw) > 100
    assert "Test" in result.raw or "test" in result.raw

def test_task_outputs():
    crew = MyCrew()
    result = crew.crew().kickoff(inputs={"topic": "Test"})

    assert len(result.tasks_output) >= 2
    for task_output in result.tasks_output:
        assert task_output.raw is not None
```

---

## Deployment to CrewAI AOP

### AOP (Agent Operations Platform)

CrewAI's managed platform for deploying and monitoring agent crews.

### Authentication

```bash
# Login to AOP
crewai login
```

**Process:**
1. Browser opens for authentication
2. Complete OAuth flow
3. Token stored locally

### Create Deployment

```bash
# Create new deployment
crewai deploy create

# With specific name
crewai deploy create --name "production-crew"
```

### Push to AOP

```bash
# Push current project
crewai deploy push

# Push with tag
crewai deploy push --tag v1.0.0
```

### Check Status

```bash
# Deployment status
crewai deploy status

# Detailed status
crewai deploy status --verbose
```

### Manage Deployments

```bash
# List all deployments
crewai deploy list

# View logs
crewai deploy logs

# View specific deployment logs
crewai deploy logs --deployment my-crew

# Delete deployment
crewai deploy delete --name my-crew
```

---

## Environment Variables

### Core Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI API access | Required |
| `ANTHROPIC_API_KEY` | Claude API access | Optional |
| `SERPER_API_KEY` | Web search tool | Optional |
| `FIRECRAWL_API_KEY` | Web scraping | Optional |

### LLM Configuration

```bash
# Default model
export OPENAI_MODEL_NAME="gpt-4o"

# Custom base URL (for Azure, local, etc.)
export OPENAI_API_BASE="https://your-endpoint.azure.com"

# Temperature
export OPENAI_TEMPERATURE="0.7"
```

### Memory Configuration

```bash
# Memory storage path
export CREWAI_MEMORY_PATH="/path/to/memory"

# Disable memory
export CREWAI_DISABLE_MEMORY="true"
```

### Logging

```bash
# Verbose logging
export CREWAI_LOG_LEVEL="DEBUG"

# Log file
export CREWAI_LOG_FILE="/path/to/crewai.log"
```

### .env File

```bash
# .env
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
SERPER_API_KEY=...
CREWAI_LOG_LEVEL=INFO
```

---

## Configuration Files

### agents.yaml

```yaml
researcher:
  role: Senior Research Analyst
  goal: >
    Uncover cutting-edge developments in {topic}
    and provide comprehensive analysis
  backstory: >
    You are a seasoned research analyst with 15 years
    of experience in technology research. Known for
    thorough analysis and attention to detail.
  tools:
    - SerperDevTool
    - ScrapeWebsiteTool
  llm: gpt-4o
  verbose: true

writer:
  role: Technical Content Writer
  goal: >
    Create engaging, well-structured content that
    makes complex topics accessible
  backstory: >
    Expert writer specializing in technology topics.
    You transform research into compelling narratives.
  llm: gpt-4o-mini
  verbose: true
```

### tasks.yaml

```yaml
research_task:
  description: >
    Research {topic} thoroughly.
    Focus on:
    - Key trends and developments
    - Major players and competitors
    - Recent innovations
    - Future predictions

    Current year is 2025.
  expected_output: >
    Comprehensive research report in markdown format:
    - Executive summary (200 words max)
    - 5-7 key findings with evidence
    - Source citations
  agent: researcher
  tools:
    - SerperDevTool

writing_task:
  description: >
    Using the research findings, create an engaging
    article about {topic} for a technical audience.
  expected_output: >
    1000-word article in markdown with:
    - Compelling headline
    - Introduction hook
    - 3-4 main sections with subheadings
    - Conclusion with key takeaways
  agent: writer
  context:
    - research_task
  output_file: output/{topic}_article.md
```

### pyproject.toml

```toml
[tool.poetry]
name = "my-crew"
version = "0.1.0"
description = "My CrewAI project"

[tool.poetry.dependencies]
python = ">=3.10,<3.13"
crewai = "^0.80.0"
crewai-tools = "^0.14.0"

[tool.poetry.scripts]
my-crew = "my_crew.main:run"
train = "my_crew.main:train"
test = "my_crew.main:test"
```

---

## Monitoring and Observability

### Built-in Logging

```python
crew = Crew(
    agents=[...],
    tasks=[...],
    verbose=True,  # Enable logging
    output_log_file="logs/execution.log"  # Save to file
)
```

### Token Usage Tracking

```python
result = crew.kickoff(inputs={"topic": "AI"})

# Total usage
print(f"Total tokens: {result.token_usage}")

# Per-task breakdown
for i, task_output in enumerate(result.tasks_output):
    print(f"Task {i+1}: {task_output.description[:50]}...")
```

### Custom Callbacks

```python
def on_task_complete(output):
    """Called after each task completion."""
    timestamp = datetime.now().isoformat()
    log_entry = {
        "timestamp": timestamp,
        "task": output.description[:100],
        "output_length": len(output.raw),
        "agent": output.agent
    }
    # Send to monitoring system
    send_to_datadog(log_entry)

task = Task(
    description="...",
    callback=on_task_complete,
    ...
)
```

### Integration with External Services

```python
# OpenTelemetry integration
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider

trace.set_tracer_provider(TracerProvider())
tracer = trace.get_tracer(__name__)

class MonitoredCrew:
    def run(self, inputs: dict):
        with tracer.start_as_current_span("crew_execution"):
            crew = Crew(...)
            return crew.kickoff(inputs=inputs)
```

---

## Production Best Practices

### 1. Environment Separation

```python
import os

def get_llm():
    env = os.getenv("CREWAI_ENV", "development")

    if env == "production":
        return LLM(model="gpt-4o", temperature=0.1)
    else:
        return LLM(model="gpt-4o-mini", temperature=0.7)
```

### 2. Error Handling

```python
from crewai import Crew
import logging

logger = logging.getLogger(__name__)

def run_crew_safely(inputs: dict) -> dict:
    try:
        crew = Crew(...)
        result = crew.kickoff(inputs=inputs)
        return {
            "success": True,
            "output": result.raw,
            "tokens": result.token_usage
        }
    except Exception as e:
        logger.error(f"Crew execution failed: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }
```

### 3. Rate Limiting

```python
agent = Agent(
    role="API Consumer",
    max_rpm=10,  # Limit requests per minute
    ...
)
```

### 4. Caching

```python
agent = Agent(
    role="Researcher",
    cache=True,  # Cache tool results
    ...
)
```

### 5. Timeout Configuration

```python
agent = Agent(
    role="Processor",
    max_execution_time=300,  # 5 minutes max
    max_iter=15,  # Max iterations
    ...
)
```

### 6. Secrets Management

```python
# Use environment variables
import os

api_key = os.getenv("CUSTOM_API_KEY")
if not api_key:
    raise ValueError("CUSTOM_API_KEY not set")

# Or use secrets manager
from my_secrets import get_secret
api_key = get_secret("custom-api-key")
```

---

## CLI Command Reference

### Project Management

| Command | Description |
|---------|-------------|
| `crewai create crew NAME` | Create new crew project |
| `crewai create flow NAME` | Create new flow project |
| `crewai run` | Execute crew/flow |
| `crewai train -n N` | Train with N iterations |
| `crewai test` | Run tests |

### Deployment

| Command | Description |
|---------|-------------|
| `crewai login` | Authenticate with AOP |
| `crewai deploy create` | Create deployment |
| `crewai deploy push` | Push to AOP |
| `crewai deploy status` | Check deployment status |
| `crewai deploy list` | List deployments |
| `crewai deploy logs` | View logs |
| `crewai deploy delete` | Delete deployment |

### Utilities

| Command | Description |
|---------|-------------|
| `crewai --version` | Show version |
| `crewai --help` | Show help |
| `crewai install` | Install dependencies |
| `crewai update` | Update CrewAI |

---

## Troubleshooting

### Common Issues

#### 1. API Key Not Found

```
Error: OPENAI_API_KEY not set
```

**Solution:**
```bash
export OPENAI_API_KEY="sk-..."
# Or add to .env file
```

#### 2. Memory Path Issues

```
Error: Cannot write to memory path
```

**Solution:**
```bash
export CREWAI_MEMORY_PATH="/writable/path"
# Or disable memory
export CREWAI_DISABLE_MEMORY="true"
```

#### 3. Rate Limiting

```
Error: Rate limit exceeded
```

**Solution:**
```python
agent = Agent(
    ...,
    max_rpm=5,  # Lower request rate
)
```

#### 4. Timeout Errors

```
Error: Task execution timeout
```

**Solution:**
```python
agent = Agent(
    ...,
    max_execution_time=600,  # Increase timeout
    max_iter=30  # Allow more iterations
)
```

#### 5. Import Errors

```
ModuleNotFoundError: No module named 'crewai_tools'
```

**Solution:**
```bash
pip install crewai-tools
```

### Debug Mode

```python
# Enable maximum verbosity
crew = Crew(
    ...,
    verbose=True,
    output_log_file="debug.log"
)

# Or via environment
export CREWAI_LOG_LEVEL="DEBUG"
```

### Getting Help

```bash
# CLI help
crewai --help
crewai create --help
crewai deploy --help

# Documentation
# https://docs.crewai.com

# Community
# https://community.crewai.com
```
