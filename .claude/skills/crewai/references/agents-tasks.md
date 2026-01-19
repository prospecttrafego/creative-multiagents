# Agents and Tasks: Complete Configuration Guide

This reference provides detailed documentation for configuring Agents and Tasks in CrewAI, including all available attributes, best practices, and advanced patterns.

## Agents: The Specialized Workers

Agents are autonomous AI entities designed to execute tasks, make decisions, and collaborate with other agents. Each agent is defined by a persona that shapes its behavior and expertise.

### Core Attributes (Required)

#### role
Specifies the agent's function and specialty within the team.

```python
role="Senior Market Research Analyst"
role="Technical Documentation Writer"
role="Code Review Specialist"
```

**Impact:** Defines the primary context for the LLM. A well-defined role guides the model to adopt specific tone, reasoning style, and domain knowledge.

#### goal
The individual objective that directs all agent decisions and actions.

```python
goal="Identify emerging market trends and competitive threats"
goal="Create clear, developer-friendly documentation"
goal="Find bugs, security vulnerabilities, and code quality issues"
```

**Impact:** Provides clear, measurable direction. The goal serves as the primary directive for decision-making.

#### backstory
Context that provides personality, depth, and expertise to the agent.

```python
backstory="""You are a veteran market analyst with 15 years of experience
in the tech industry. You have a keen eye for disruptive technologies
and have predicted several major market shifts. You prioritize data-driven
insights and always cite your sources."""
```

**Impact:** Enriches LLM context with narrative that influences behavior. A detailed backstory improves creativity, perceived specialization, and execution consistency.

### Optional Attributes

#### tools
List of tools the agent can use to accomplish tasks.

```python
from crewai_tools import SerperDevTool, FileReadTool

agent = Agent(
    role="Researcher",
    tools=[SerperDevTool(), FileReadTool()],
    ...
)
```

**Impact:** Defines and limits agent capabilities. Specifying tools ensures the agent uses only approved capabilities.

#### llm
Custom LLM for this specific agent, overriding crew default.

```python
from crewai import LLM

agent = Agent(
    role="Complex Analyst",
    llm=LLM(model="gpt-4o", temperature=0.2),
    ...
)
```

**Use Cases:**
- Premium model for complex reasoning tasks
- Fast model for simple processing
- Creative model for content generation

#### function_calling_llm
Separate LLM optimized for tool/function calls.

```python
agent = Agent(
    role="Tool User",
    llm=LLM(model="gpt-4o"),  # Main reasoning
    function_calling_llm=LLM(model="gpt-4o-mini"),  # Tool calls
    ...
)
```

**Impact:** Optimizes cost and performance by using efficient models for structured tool interactions.

#### memory
Enable memory to retain information across interactions.

```python
agent = Agent(
    role="Analyst",
    memory=True,
    ...
)
```

**Impact:** Agent learns from past interactions and maintains context about entities and decisions over time.

#### verbose
Enable detailed logging for debugging.

```python
agent = Agent(
    role="Debug Agent",
    verbose=True,
    ...
)
```

**Impact:** Provides complete visibility into agent reasoning, tool selection, and decision flow.

#### allow_delegation
Allow agent to delegate tasks to other team members.

```python
agent = Agent(
    role="Project Manager",
    allow_delegation=True,  # Gets Delegate Work + Ask Question tools
    ...
)
```

**Impact:** When enabled, agent receives:
1. **Delegate Work Tool**: Assign subtasks to colleagues
2. **Ask Question Tool**: Query other agents for information

**Best Practice:** Enable for coordinators/managers; disable for focused specialists to avoid delegation loops.

#### max_iter
Maximum iterations for task completion (prevents infinite loops).

```python
agent = Agent(
    role="Iterative Processor",
    max_iter=15,  # Default: 25
    ...
)
```

#### max_execution_time
Maximum time allowed for task completion (in seconds).

```python
agent = Agent(
    role="Time-Sensitive Agent",
    max_execution_time=300,  # 5 minutes
    ...
)
```

#### max_retry_limit
Number of retries on error before failing.

```python
agent = Agent(
    role="Resilient Agent",
    max_retry_limit=3,
    ...
)
```

#### max_rpm
Maximum requests per minute to external services.

```python
agent = Agent(
    role="API Consumer",
    max_rpm=10,  # Rate limit
    ...
)
```

#### cache
Enable caching for tool usage results.

```python
agent = Agent(
    role="Cached Agent",
    cache=True,  # Avoid repeated tool calls with same params
    ...
)
```

#### reasoning
Enable pre-execution planning and reflection.

```python
agent = Agent(
    role="Strategic Planner",
    reasoning=True,
    max_reasoning_attempts=3,
    ...
)
```

**Impact:** Agent creates a step-by-step execution plan before starting, evaluates readiness, and refines until confident.

#### knowledge_sources
Attach knowledge bases for passive reference.

```python
from crewai.knowledge.source import TextFileKnowledgeSource

knowledge = TextFileKnowledgeSource(file_paths=["context.txt"])
agent = Agent(
    role="Informed Agent",
    knowledge_sources=[knowledge],
    ...
)
```

---

## Tasks: The Work Assignments

Tasks are the concrete assignments that agents execute. Task quality is the single most important factor for CrewAI success.

### The 80/20 Rule

**Dedicate 80% of development effort to Task design.**

A well-defined task with clear instructions and detailed expected output can elevate a mediocre agent to exceptional performance. Conversely, a vague task will cause even the most sophisticated agent to fail.

### Core Attributes

#### description
Clear, detailed instructions for what the task involves.

**Bad (Vague):**
```python
description="Analyze the market."
```

**Good (Detailed):**
```python
description="""
Analyze the AI market in 2024, focusing on RAG startups.
Identify the top 5 players, their core technologies, and pricing models.
Provide specific use case examples for each.
Consider both established companies and emerging startups.
"""
```

#### expected_output
**The most critical attribute.** Detailed description of what successful completion looks like.

**Bad:**
```python
expected_output="A market analysis report."
```

**Good:**
```python
expected_output="""
A comprehensive market analysis report in Markdown format containing:
- Executive summary (3 paragraphs max)
- Table with top 5 players: Company, Technology, Pricing, Key Use Case
- Detailed analysis section for each player (200-300 words each)
- Market trends section with 3-5 key observations
- Conclusion with actionable recommendations
"""
```

#### agent
The agent responsible for executing this task. Required for Sequential process.

```python
task = Task(
    description="...",
    expected_output="...",
    agent=researcher
)
```

### Dependency and Context Attributes

#### context
List of tasks whose outputs feed into this task.

```python
research_task = Task(description="Research...", agent=researcher, ...)

analysis_task = Task(
    description="Analyze the research findings...",
    agent=analyst,
    context=[research_task],  # Gets research_task output as input
    ...
)
```

**Impact:** Creates task dependencies. The context task must complete before this task starts.

#### async_execution
Run task in background without blocking.

```python
task = Task(
    description="Long-running analysis...",
    async_execution=True,
    ...
)
```

**Use Case:** Long-duration tasks that don't block subsequent work. Use `context` to synchronize results later.

### Output Configuration

#### output_json
Ensure output conforms to a Pydantic model as JSON.

```python
from pydantic import BaseModel

class MarketReport(BaseModel):
    title: str
    findings: list[str]
    recommendation: str

task = Task(
    description="Produce market analysis...",
    expected_output="Structured JSON report",
    output_json=MarketReport,
    ...
)
```

#### output_pydantic
Return output as a typed Pydantic object.

```python
task = Task(
    description="Analyze data...",
    output_pydantic=MarketReport,
    ...
)

# Access result as typed object
result = crew.kickoff()
print(result.pydantic.title)
print(result.pydantic.findings)
```

#### output_file
Save task output directly to a file.

```python
task = Task(
    description="Generate report...",
    output_file="reports/analysis.md",
    create_directory=True,  # Auto-create directories (default: True)
    ...
)
```

#### markdown
Format output using Markdown syntax.

```python
task = Task(
    description="Write documentation...",
    markdown=True,
    ...
)
```

### Validation and Quality

#### guardrails
Validation functions or descriptions to verify output quality.

**Function-based guardrail:**
```python
def validate_word_count(output):
    word_count = len(output.split())
    if word_count < 500:
        return (False, f"Output too short: {word_count} words, need 500+")
    return (True, output)

task = Task(
    description="Write article...",
    guardrails=[validate_word_count],
    ...
)
```

**LLM-based guardrail:**
```python
task = Task(
    description="Write marketing copy...",
    guardrails=[
        validate_word_count,  # Function
        "Ensure the content is professional and free of jargon",  # LLM
    ],
    guardrail_max_retries=3,
    ...
)
```

#### human_input
Require human review before finalizing.

```python
task = Task(
    description="Draft important communication...",
    human_input=True,
    ...
)
```

### Task-Specific Tools

#### tools
Limit tools available for this specific task.

```python
task = Task(
    description="Search and summarize...",
    tools=[SerperDevTool()],  # Only search tool for this task
    ...
)
```

### Callback

#### callback
Function executed after task completion.

```python
def on_task_complete(output):
    print(f"Task completed with output: {output}")
    # Log, notify, trigger other systems...

task = Task(
    description="...",
    callback=on_task_complete,
    ...
)
```

---

## YAML Configuration (Recommended)

Define agents and tasks in YAML for better organization:

### agents.yaml

```yaml
researcher:
  role: Senior Research Analyst
  goal: Uncover cutting-edge developments in AI and data science
  backstory: >
    You're a seasoned researcher with a keen eye for emerging trends.
    You're known for your ability to find the most relevant information
    and present it in a clear, concise manner.

writer:
  role: Technical Content Writer
  goal: Craft compelling content about tech discoveries
  backstory: >
    You're a skilled writer who specializes in making complex
    technical topics accessible to a broad audience. You focus on
    clarity, accuracy, and engagement.
```

### tasks.yaml

```yaml
research_task:
  description: >
    Conduct thorough research about {topic}.
    Identify key trends, major players, and emerging technologies.
    Current year is 2025.
  expected_output: >
    A comprehensive research report with:
    - Executive summary (max 200 words)
    - 5-7 key findings with supporting evidence
    - List of sources consulted
  agent: researcher

writing_task:
  description: >
    Using the research findings, write an engaging article
    about {topic} for a technical audience.
  expected_output: >
    A 1000-word article in markdown format with:
    - Compelling headline
    - Introduction hook
    - 3-4 main sections with subheadings
    - Conclusion with key takeaways
  agent: writer
  context:
    - research_task
  output_file: articles/{topic}.md
```

### Loading YAML in Code

```python
from crewai import Agent, Task, Crew
from crewai.project import CrewBase, agent, task, crew

@CrewBase
class MyResearchCrew:
    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['researcher'],
            tools=[SerperDevTool()],
            verbose=True
        )

    @agent
    def writer(self) -> Agent:
        return Agent(
            config=self.agents_config['writer'],
            verbose=True
        )

    @task
    def research_task(self) -> Task:
        return Task(config=self.tasks_config['research_task'])

    @task
    def writing_task(self) -> Task:
        return Task(
            config=self.tasks_config['writing_task'],
            output_file='output/article.md'
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True
        )
```

---

## Best Practices Summary

### Agents
1. **Specific roles** - "SaaS Revenue Analyst" not "Analyst"
2. **Clear goals** - Measurable, focused objectives
3. **Rich backstory** - Domain expertise, working style, quality standards
4. **Strategic delegation** - Enable for coordinators, disable for specialists
5. **Appropriate LLM** - Match model capabilities to agent responsibilities

### Tasks
1. **Detailed descriptions** - Include context, constraints, methodology
2. **Precise expected_output** - Format, structure, length, quality criteria
3. **Use context** - Chain tasks with explicit dependencies
4. **Add guardrails** - Validate critical outputs
5. **YAML configuration** - Separate configuration from code for maintainability
