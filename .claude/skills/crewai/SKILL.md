---
name: CrewAI Framework
description: >-
  Use this skill when the user asks to "create a crew", "build AI agents",
  "create multi-agent system", "orchestrate agents", "implement CrewAI",
  "create tasks for agents", "use flows in CrewAI", "deploy a crew",
  "configure agent tools", "implement RAG with CrewAI", "create hierarchical agents",
  "train agents", "add memory to agents", "use guardrails", or mentions CrewAI
  concepts like Agents, Tasks, Crews, Flows, Processes (Sequential/Hierarchical),
  Knowledge, Memory, Guardrails, or the 80/20 rule. Provides comprehensive guidance
  for building autonomous AI agent teams using the CrewAI framework.
version: 1.1.0
---

# CrewAI Framework

Build autonomous AI agent teams that collaborate to solve complex tasks. Think of CrewAI as a digital company: Agents are specialized employees, Tasks are their work orders, Crews are the teams, and Processes define how they collaborate.

> **See also:** `examples/basic-crew.py` for a complete working example.

## The 80/20 Rule: The Most Critical Principle

**Dedicate 80% of effort to Task design, only 20% to Agent definition.**

A well-defined Task with clear instructions and expected output elevates even a mediocre agent to exceptional performance. A poorly structured Task causes even the most sophisticated agent to fail. Most CrewAI failures stem from Task design deficiencies, not agent limitations.

> **Deep dive:** See `references/agents-tasks.md` for complete Task configuration patterns.

## The Four Pillars of CrewAI

| Pillar | Purpose | Key Attributes |
|--------|---------|----------------|
| **Agents** | Autonomous specialized workers | `role`, `goal`, `backstory`, `tools`, `llm` |
| **Tasks** | Concrete work assignments | `description`, `expected_output`, `agent`, `context` |
| **Crews** | Team organization container | `agents`, `tasks`, `process`, `memory` |
| **Processes** | Execution strategy | `Sequential` (linear) or `Hierarchical` (managed) |

## Quick Start Pattern

```python
from crewai import Agent, Task, Crew, Process

# 1. Define Agents
researcher = Agent(
    role="Research Analyst",
    goal="Find accurate information on the given topic",
    backstory="Expert researcher with keen attention to detail"
)

writer = Agent(
    role="Content Writer",
    goal="Create engaging, well-structured content",
    backstory="Skilled writer who makes complex topics accessible"
)

# 2. Define Tasks (invest 80% effort here!)
research_task = Task(
    description="Research {topic} thoroughly. Identify key facts, trends, and insights.",
    expected_output="A comprehensive research summary with 5 key findings in markdown format",
    agent=researcher
)

writing_task = Task(
    description="Write an article based on the research findings.",
    expected_output="A 500-word article in markdown with clear sections and engaging tone",
    agent=writer,
    context=[research_task]  # Uses research output as input
)

# 3. Create Crew
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, writing_task],
    process=Process.sequential,
    verbose=True
)

# 4. Execute
result = crew.kickoff(inputs={"topic": "AI Agents"})
```

## Crews vs Flows: Decision Guide

| Use Crews for... | Use Flows for... |
|------------------|------------------|
| Autonomous, creative problem-solving | Precise, deterministic workflows |
| Ambiguous tasks requiring exploration | Conditional logic (if/then branching) |
| Collaborative intelligence | Complex state management |
| Research and analysis | Structured outputs (JSON, XML) |
| Open-ended problems | Orchestrating multiple Crews |

**Rule:** Use **Crews** for autonomy and creative exploration; use **Flows** for precision, state control, and structured decision flows.

> **Deep dive:** See `references/flows.md` for @start/@listen/@router decorators and state management.
> **Example:** See `examples/flow-with-crew.py` for a complete Flow implementation.

## Process Types

### Sequential Process (Default)
Tasks execute linearly. Output from one task flows as context to the next. Each task requires an assigned agent.

```python
crew = Crew(
    agents=[agent1, agent2],
    tasks=[task1, task2],
    process=Process.sequential
)
```

### Hierarchical Process
A Manager agent coordinates the team, dynamically delegating tasks to the most qualified agent.

```python
from crewai import LLM

crew = Crew(
    agents=[agent1, agent2],
    tasks=[task1, task2],
    process=Process.hierarchical,
    manager_llm=LLM(model="gpt-4o")
)
```

**Best Practice:** Start with Sequential to validate workflow; migrate to Hierarchical only when complexity requires intelligent supervision.

> **Deep dive:** See `references/crews-processes.md` for delegation patterns and manager configuration.
> **Example:** See `examples/hierarchical-crew.py` for custom manager agent setup.

## Agent Configuration Reference

> **Complete reference:** See `references/customize-agents.md` for all agent attributes and templates.

| Attribute | Purpose | Default |
|-----------|---------|---------|
| `role` | Function/specialty in team | Required |
| `goal` | Individual objective guiding decisions | Required |
| `backstory` | Context defining personality/expertise | Required |
| `tools` | List of tools agent can use | `[]` |
| `llm` | Specific LLM for this agent | Crew default |
| `memory` | Enable memory across interactions | `False` |
| `verbose` | Enable detailed logging | `False` |
| `allow_delegation` | Can delegate to other agents | `False` |
| `reasoning` | Create execution plan before acting | `False` |
| `max_iter` | Maximum iterations per task | `25` |

## Task Configuration Reference

> **Complete reference:** See `references/agents-tasks.md` for all task attributes and best practices.

| Attribute | Purpose |
|-----------|---------|
| `description` | Clear instructions for what to do |
| `expected_output` | **Critical:** Detailed success criteria |
| `agent` | Assigned agent (required for Sequential) |
| `context` | List of tasks whose output feeds this task |
| `tools` | Tools limited to this task |
| `output_json` | Pydantic model for JSON output |
| `output_pydantic` | Pydantic model for typed output |
| `output_file` | Save output to file |
| `async_execution` | Run in background |
| `human_input` | Require human review |
| `guardrails` | Validation functions/descriptions |

> **Advanced:** See `references/advanced-features.md` for guardrails, memory, and reasoning patterns.
> **Human input:** See `references/human-input.md` for interactive workflow patterns.

## Enhancing Agent Intelligence

> **Complete reference:** See `references/tools-knowledge.md` for Knowledge sources, RAG, and built-in tools.

### Knowledge (Passive Reference)
Use Knowledge sources when agents need to consult reference material:

```python
from crewai.knowledge.source import TextFileKnowledgeSource

knowledge = TextFileKnowledgeSource(file_paths=["data/context.txt"])
agent = Agent(role="Analyst", ..., knowledge_sources=[knowledge])
```

### RAG Tools (Active Search)
Use RAG tools when agents need to search large document collections:

```python
from crewai_tools import RagTool

rag = RagTool(source="./documents/")
agent = Agent(role="Researcher", ..., tools=[rag])
```

### Reasoning (Pre-execution Planning)
Enable reasoning when agents need to plan before executing:

```python
agent = Agent(role="Strategist", ..., reasoning=True)
```

## Delegation Pattern

Enable collaboration between agents:

```python
coordinator = Agent(
    role="Project Manager",
    allow_delegation=True  # Gets Delegate Work + Ask Question tools
)

specialist = Agent(
    role="Data Analyst",
    allow_delegation=False  # Focused execution, no loops
)
```

**Recommendation:** Enable delegation for coordinators; disable for focused specialists to avoid unnecessary loops.

## CLI Commands Reference

> **Complete reference:** See `references/deployment-cli.md` for all CLI options and deployment configuration.

| Command | Purpose |
|---------|---------|
| `crewai create crew NAME` | Scaffold new crew project |
| `crewai create flow NAME` | Scaffold new flow project |
| `crewai run` | Execute the crew/flow |
| `crewai train -n 5` | Train agents with human feedback |
| `crewai test` | Run performance tests |
| `crewai deploy create` | Create deployment on AOP |
| `crewai deploy push` | Push to AOP platform |
| `crewai deploy status` | Check deployment status |

## Project Structure (YAML-based)

```
my_crew/
├── src/my_crew/
│   ├── config/
│   │   ├── agents.yaml    # Agent definitions
│   │   └── tasks.yaml     # Task definitions
│   ├── crew.py            # Crew orchestration
│   └── main.py            # Entry point
└── pyproject.toml
```

## Common Patterns

> **Custom tools:** See `examples/custom-tool.py` for @tool decorator, BaseTool class, and StructuredTool patterns.

### Multi-Model Strategy
Assign different LLMs based on agent role:

```python
manager_llm = LLM(model="gpt-4o", temperature=0.1)      # Reasoning
creative_llm = LLM(model="claude-3-5-sonnet", temperature=0.7)  # Content
fast_llm = LLM(model="gpt-4o-mini", temperature=0)     # Processing

manager = Agent(role="Manager", llm=manager_llm, ...)
writer = Agent(role="Writer", llm=creative_llm, ...)
processor = Agent(role="Processor", llm=fast_llm, ...)
```

### Structured Output
Ensure consistent, typed results:

```python
from pydantic import BaseModel

class Report(BaseModel):
    title: str
    findings: list[str]
    recommendation: str

task = Task(
    description="Analyze the data and produce a report",
    expected_output="Structured analysis report",
    output_pydantic=Report
)
```

## Additional Resources

### Reference Files by Topic

**Getting Started:**
- `references/agents-tasks.md` → Agent/task configuration, the 80/20 rule in practice
- `references/crews-processes.md` → Sequential vs Hierarchical, when to use each

**Workflows and State:**
- `references/flows.md` → @start/@listen/@router decorators, state management, routing
- `references/custom-manager.md` → Custom manager agents for hierarchical process

**Tools and Knowledge:**
- `references/tools-knowledge.md` → Built-in tools, RAG, Knowledge sources
- `references/customize-agents.md` → All agent attributes and configuration templates

**Advanced Patterns:**
- `references/advanced-features.md` → Guardrails, Memory, Reasoning
- `references/human-input.md` → Human-in-the-loop patterns, interactive workflows

**Deployment:**
- `references/deployment-cli.md` → CLI reference, AOP deployment, environment variables

### Working Examples

| Example | Use Case | Key Concepts |
|---------|----------|--------------|
| `examples/basic-crew.py` | Starting point | Sequential process, task context |
| `examples/hierarchical-crew.py` | Complex coordination | Manager agent, delegation |
| `examples/flow-with-crew.py` | Multi-stage pipelines | @router, state, crew factories |
| `examples/custom-tool.py` | Extending capabilities | @tool, BaseTool, StructuredTool |

## Key Takeaways

1. **Apply the 80/20 Rule**: Invest 80% effort in Task design with clear `expected_output`
2. **Start Sequential**: Validate workflow before adding Hierarchical complexity
3. **Choose Crews or Flows**: Use Crews for autonomy; use Flows for precision and control
4. **Select Knowledge or RAG**: Use Knowledge for passive reference; use RAG for active search
5. **Configure Delegation**: Enable for coordinators; disable for specialists
6. **Match LLMs to Roles**: Assign model capabilities to agent responsibilities
