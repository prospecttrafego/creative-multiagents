# Customize Agents: Complete Attribute Reference

This reference provides comprehensive documentation for tailoring agents to specific roles, tasks, and advanced customizations within CrewAI.

## Overview

Crafting an efficient CrewAI team hinges on the ability to dynamically tailor AI agents to meet unique project requirements. This guide covers all customizable attributes from basic to advanced.

---

## Core Attributes (Required)

### role

Specifies the agent's function and specialty within the team.

```python
role="Senior Market Research Analyst"
role="Technical Documentation Writer"
role="Code Review Specialist"
```

**Impact:** Defines the primary context for the LLM. A well-defined role guides the model to adopt specific tone, reasoning style, and domain knowledge.

**Best Practice:** Be specific. "SaaS Revenue Analyst" is better than "Analyst".

### goal

The individual objective that directs all agent decisions and actions.

```python
goal="Identify emerging market trends and competitive threats"
goal="Create clear, developer-friendly documentation"
goal="Find bugs, security vulnerabilities, and code quality issues"
```

**Impact:** Provides clear, measurable direction. The goal serves as the primary directive for decision-making.

### backstory

Context that provides personality, depth, and expertise to the agent.

```python
backstory="""You are a veteran market analyst with 15 years of experience
in the tech industry. You have a keen eye for disruptive technologies
and have predicted several major market shifts. You prioritize data-driven
insights and always cite your sources."""
```

**Impact:** Enriches LLM context with narrative that influences behavior. A detailed backstory improves creativity, perceived specialization, and execution consistency.

---

## Optional Attributes

### Complete Attribute Reference Table

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `tools` | List | `[]` | Tools the agent can use |
| `llm` | LLM | Crew default | Specific language model |
| `function_calling_llm` | LLM | None | LLM for tool calls |
| `memory` | bool | `False` | Enable memory across interactions |
| `verbose` | bool | `False` | Enable detailed logging |
| `allow_delegation` | bool | `False` | Can delegate to other agents |
| `max_iter` | int | `25` | Maximum iterations per task |
| `max_execution_time` | int | None | Max time in seconds |
| `max_retry_limit` | int | `2` | Retries on error |
| `max_rpm` | int | None | Max requests per minute |
| `cache` | bool | `True` | Cache tool results |
| `reasoning` | bool | `False` | Pre-execution planning |
| `knowledge_sources` | List | `[]` | Knowledge bases to reference |
| `respect_context_window` | bool | `True` | Auto-manage context size |
| `use_system_prompt` | bool | `True` | Use system prompt |
| `system_template` | str | None | Custom system template |
| `prompt_template` | str | None | Custom prompt template |
| `response_template` | str | None | Custom response template |

---

## Language Model Customization

### Agent-Specific LLM

Override the crew's default LLM for specific agents:

```python
from crewai import Agent, LLM

# Premium model for complex reasoning
strategist = Agent(
    role="Strategy Consultant",
    goal="Develop comprehensive business strategies",
    backstory="Senior McKinsey consultant with 20 years experience",
    llm=LLM(model="gpt-4o", temperature=0.2)
)

# Fast model for simple processing
formatter = Agent(
    role="Data Formatter",
    goal="Format and structure data outputs",
    backstory="Expert at data transformation and formatting",
    llm=LLM(model="gpt-4o-mini", temperature=0)
)

# Creative model for content
writer = Agent(
    role="Creative Writer",
    goal="Create engaging, original content",
    backstory="Award-winning copywriter",
    llm=LLM(model="claude-3-5-sonnet", temperature=0.8)
)
```

### Function Calling LLM

Separate LLM optimized for tool interactions:

```python
agent = Agent(
    role="Research Analyst",
    goal="Gather and analyze information",
    backstory="Expert researcher",
    llm=LLM(model="gpt-4o"),  # Main reasoning
    function_calling_llm=LLM(model="gpt-4o-mini")  # Tool calls (faster/cheaper)
)
```

**Use Case:** Optimize cost by using cheaper models for structured tool calls while maintaining quality for reasoning.

---

## Performance Settings

### Verbose Mode

Enable detailed logging for debugging and optimization:

```python
agent = Agent(
    role="Debug Agent",
    verbose=True,  # See reasoning, tool calls, decisions
    ...
)
```

**Output includes:**
- Agent reasoning process
- Tool selection decisions
- Intermediate outputs
- Error handling steps

### Rate Limiting (max_rpm)

Control requests to external services:

```python
agent = Agent(
    role="API Consumer",
    max_rpm=10,  # Max 10 requests per minute
    ...
)

# Or no limit
agent = Agent(
    role="Unrestricted Agent",
    max_rpm=None,  # No rate limiting
    ...
)
```

### Iteration Limits (max_iter)

Prevent infinite loops or excessive processing:

```python
agent = Agent(
    role="Iterative Processor",
    max_iter=15,  # Default is 25
    ...
)
```

**Behavior:** When approaching the limit, agent will attempt to produce its best answer with available information.

### Execution Timeout (max_execution_time)

Set maximum time for task completion:

```python
agent = Agent(
    role="Time-Sensitive Agent",
    max_execution_time=300,  # 5 minutes max
    ...
)
```

### Retry Configuration (max_retry_limit)

Handle transient errors gracefully:

```python
agent = Agent(
    role="Resilient Agent",
    max_retry_limit=3,  # Retry up to 3 times on error
    ...
)
```

---

## Tools Configuration

### Assigning Tools

```python
from crewai import Agent
from crewai_tools import SerperDevTool, FileReadTool, ScrapeWebsiteTool

# Multiple tools for comprehensive capabilities
researcher = Agent(
    role="Research Analyst",
    goal="Gather comprehensive information",
    backstory="Expert researcher with diverse data sources",
    tools=[
        SerperDevTool(),      # Web search
        ScrapeWebsiteTool(),  # Page content extraction
        FileReadTool()        # Local file reading
    ]
)

# Focused tool set for specific role
writer = Agent(
    role="Content Writer",
    goal="Create polished content",
    backstory="Professional writer",
    tools=[FileReadTool()]  # Only needs to read reference files
)
```

### Tool Caching

Control whether tool results are cached:

```python
# Cache enabled (default) - repeated calls with same params return cached result
agent = Agent(
    role="Cached Agent",
    cache=True,
    ...
)

# Cache disabled - every tool call executes fresh
agent = Agent(
    role="Fresh Data Agent",
    cache=False,  # Always get fresh results
    ...
)
```

---

## Delegation and Autonomy

### Enabling Delegation

When `allow_delegation=True`, agent receives collaboration tools:

```python
coordinator = Agent(
    role="Project Coordinator",
    goal="Coordinate team efforts effectively",
    backstory="Experienced project manager",
    allow_delegation=True  # Gets Delegate Work + Ask Question tools
)
```

**Delegation Tools:**
1. **Delegate Work**: Assign subtasks to team members
2. **Ask Question**: Query other agents for information

### Delegation Pattern

```python
# Manager/Coordinator: can delegate
manager = Agent(
    role="Project Manager",
    allow_delegation=True,
    ...
)

# Specialists: focused execution, no delegation
analyst = Agent(
    role="Data Analyst",
    allow_delegation=False,  # Prevents delegation loops
    ...
)

writer = Agent(
    role="Content Writer",
    allow_delegation=False,
    ...
)
```

**Best Practice:** Enable delegation only for coordinator roles. Disable for specialists to ensure focused execution and prevent loops.

---

## Memory Configuration

### Enabling Agent Memory

```python
agent = Agent(
    role="Learning Agent",
    memory=True,  # Remember past interactions
    ...
)
```

**Memory enables:**
- Context retention across task iterations
- Learning from past execution patterns
- Entity recognition and relationship tracking

---

## Reasoning (Pre-execution Planning)

### Enabling Reasoning

```python
agent = Agent(
    role="Strategic Planner",
    reasoning=True,
    max_reasoning_attempts=3,  # Refine plan up to 3 times
    ...
)
```

**Reasoning process:**
1. Agent creates step-by-step execution plan
2. Evaluates plan completeness and logic
3. Refines until confident or max attempts reached
4. Executes the finalized plan

**Best for:** Complex, multi-step tasks requiring strategic thinking.

---

## Knowledge Sources

### Attaching Knowledge Bases

```python
from crewai.knowledge.source import TextFileKnowledgeSource, PDFKnowledgeSource

# Text knowledge
company_docs = TextFileKnowledgeSource(
    file_paths=["guidelines.md", "policies.md"]
)

# PDF knowledge
technical_docs = PDFKnowledgeSource(
    file_paths=["manual.pdf", "specifications.pdf"]
)

agent = Agent(
    role="Informed Agent",
    goal="Provide accurate information based on company knowledge",
    backstory="Expert familiar with company documentation",
    knowledge_sources=[company_docs, technical_docs]
)
```

---

## Context Window Management

### Automatic Context Management

```python
agent = Agent(
    role="Long-Context Agent",
    respect_context_window=True,  # Default: auto-manage context size
    ...
)
```

**Behavior:** Automatically implements sliding context window to prevent token limit issues.

---

## Custom Templates

### System Template

Define custom system prompt format:

```python
agent = Agent(
    role="Custom Agent",
    system_template="""You are {role}.
Your goal is: {goal}
Background: {backstory}

Always respond in JSON format.""",
    ...
)
```

### Prompt Template

Define custom user prompt format:

```python
agent = Agent(
    role="Structured Agent",
    prompt_template="""Task: {task}
Context: {context}
Tools available: {tools}

Provide your response:""",
    ...
)
```

### Response Template

Define expected response format:

```python
agent = Agent(
    role="JSON Agent",
    response_template="""{
    "analysis": "...",
    "confidence": 0.0,
    "recommendations": []
}""",
    ...
)
```

### Disabling System Prompt

```python
agent = Agent(
    role="Raw Agent",
    use_system_prompt=False,  # No system prompt
    ...
)
```

---

## Complete Example

```python
import os
from crewai import Agent, LLM
from crewai_tools import SerperDevTool, FileReadTool
from crewai.knowledge.source import TextFileKnowledgeSource

# Knowledge base
company_knowledge = TextFileKnowledgeSource(
    file_paths=["company_guidelines.md", "brand_voice.md"]
)

# Fully customized agent
senior_analyst = Agent(
    # Core identity
    role="Senior Market Research Analyst",
    goal="Identify emerging market trends and provide actionable strategic insights",
    backstory="""You are a veteran market analyst with 15 years of experience
    in the technology sector. You have a proven track record of predicting
    major market shifts and providing data-driven recommendations. You
    prioritize accuracy, cite your sources, and present findings clearly.""",

    # LLM configuration
    llm=LLM(model="gpt-4o", temperature=0.2),
    function_calling_llm=LLM(model="gpt-4o-mini"),

    # Tools
    tools=[SerperDevTool(), FileReadTool()],
    cache=True,

    # Performance
    verbose=True,
    max_rpm=20,
    max_iter=30,
    max_execution_time=600,
    max_retry_limit=3,

    # Behavior
    allow_delegation=False,
    memory=True,
    reasoning=True,
    max_reasoning_attempts=2,

    # Knowledge
    knowledge_sources=[company_knowledge],

    # Context
    respect_context_window=True,
    use_system_prompt=True
)
```

---

## Best Practices Summary

### Agent Design

1. **Specific roles** - "SaaS Revenue Analyst" not "Analyst"
2. **Measurable goals** - Clear, focused objectives
3. **Rich backstory** - Include expertise, working style, quality standards
4. **Appropriate LLM** - Match model capabilities to responsibilities

### Performance

1. **Enable verbose** during development for debugging
2. **Set rate limits** when using external APIs
3. **Configure timeouts** for time-sensitive operations
4. **Use caching** for repeated operations

### Collaboration

1. **Strategic delegation** - Enable only for coordinators
2. **Disable for specialists** - Prevent loops, ensure focus
3. **Clear role boundaries** - Distinct responsibilities

### Advanced

1. **Use reasoning** for complex, multi-step tasks
2. **Attach knowledge** for domain-specific context
3. **Custom templates** for structured output requirements
4. **Memory** for learning and context retention
