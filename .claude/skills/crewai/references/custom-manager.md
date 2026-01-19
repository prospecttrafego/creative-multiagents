# Custom Manager Agent: Hierarchical Process Control

This reference provides comprehensive documentation for configuring custom manager agents in CrewAI's hierarchical process.

## Overview

In hierarchical process, a Manager agent coordinates the team, delegating tasks to specialists and reviewing outputs. CrewAI offers two approaches:

| Approach | Configuration | Use Case |
|----------|---------------|----------|
| **Manager LLM** | `manager_llm=LLM(...)` | Quick setup, default behavior |
| **Custom Manager Agent** | `manager_agent=Agent(...)` | Full control over manager persona |

---

## Manager LLM (Simple Approach)

Specify an LLM to act as the manager with default behavior:

```python
from crewai import Crew, Process, LLM

crew = Crew(
    agents=[researcher, writer, analyst],
    tasks=[task1, task2, task3],
    process=Process.hierarchical,
    manager_llm=LLM(model="gpt-4o", temperature=0.1)
)
```

**Manager LLM Responsibilities:**
- Analyze tasks and agent capabilities
- Delegate tasks to appropriate agents
- Review outputs and request revisions if needed
- Coordinate information flow between agents

**Best Practice:** Use low temperature (0.1-0.3) for consistent, deterministic coordination.

---

## Custom Manager Agent (Full Control)

Define a custom agent with specific persona, goals, and behavior:

```python
from crewai import Agent, Crew, Task, Process

# Define the custom manager
manager = Agent(
    role="Project Manager",
    goal="Efficiently manage the crew and ensure high-quality task completion",
    backstory="""You're an experienced project manager, skilled in overseeing
    complex projects and guiding teams to success. Your role is to coordinate
    the efforts of the crew members, ensuring that each task is completed on
    time and to the highest standard.""",
    allow_delegation=True,  # Critical: Manager must be able to delegate
    verbose=True
)

# Specialist agents
researcher = Agent(
    role="Researcher",
    goal="Conduct thorough research and analysis",
    backstory="Expert researcher specialized in technology and AI",
    allow_delegation=False  # Specialists focus on execution
)

writer = Agent(
    role="Senior Writer",
    goal="Create compelling content",
    backstory="Senior writer specialized in technical content",
    allow_delegation=False
)

# Task for the crew
task = Task(
    description="""Generate a list of 5 interesting ideas for an article,
    then write one captivating paragraph for each idea that showcases the
    potential of a full article on this topic.""",
    expected_output="5 bullet points with paragraphs and notes"
)

# Crew with custom manager
crew = Crew(
    agents=[researcher, writer],
    tasks=[task],
    manager_agent=manager,  # Custom manager instead of manager_llm
    process=Process.hierarchical
)

result = crew.kickoff()
```

---

## Manager Configuration Options

### Essential Attributes

| Attribute | Requirement | Purpose |
|-----------|-------------|---------|
| `role` | Required | Manager's function (e.g., "Project Manager") |
| `goal` | Required | Coordination objective |
| `backstory` | Required | Management style and expertise |
| `allow_delegation` | **Must be True** | Enable task delegation |

### Optional Attributes

```python
manager = Agent(
    role="Technical Project Manager",
    goal="Deliver high-quality technical projects on time",
    backstory="10 years managing software development teams...",
    allow_delegation=True,

    # Optional configurations
    llm=LLM(model="gpt-4o", temperature=0.1),  # Specific LLM
    verbose=True,  # Detailed logging
    memory=True,  # Remember past interactions
    max_iter=30,  # Allow more iterations for complex coordination
)
```

---

## Manager Responsibilities

### 1. Task Analysis

Manager analyzes each task to understand requirements:

```
[Manager] Analyzing task: "Generate article ideas and paragraphs"
- Requires research capabilities → Researcher agent
- Requires writing skills → Writer agent
- Execution plan: Research first, then writing
```

### 2. Agent Selection

Manager evaluates agent capabilities and assigns work:

```
[Manager] Delegating to Researcher:
  - Sub-task: "Identify 5 trending AI topics"
  - Rationale: Researcher has research expertise

[Manager] Delegating to Writer:
  - Sub-task: "Write compelling paragraphs for each topic"
  - Rationale: Writer specializes in content creation
  - Context: Research findings from previous step
```

### 3. Quality Review

Manager reviews outputs and may request revisions:

```
[Manager] Reviewing Researcher output...
- Quality: Good
- Completeness: 5/5 topics identified
- Action: Proceed to writing phase

[Manager] Reviewing Writer output...
- Quality: Needs improvement
- Issue: Paragraph 3 lacks depth
- Action: Request revision with specific feedback
```

### 4. Coordination

Manager ensures smooth information flow:

```python
# Manager automatically handles context passing
# Research output → Writer input (managed internally)
```

---

## Domain-Specific Managers

### Technical Project Manager

```python
tech_manager = Agent(
    role="Technical Project Manager",
    goal="Deliver robust technical solutions with clean architecture",
    backstory="""Senior technical PM with 15 years in software development.
    You understand technical trade-offs and can communicate effectively with
    both developers and stakeholders. You prioritize code quality, testing,
    and documentation.""",
    allow_delegation=True,
    llm=LLM(model="gpt-4o", temperature=0.1)
)
```

### Research Director

```python
research_director = Agent(
    role="Research Director",
    goal="Ensure rigorous, well-sourced research outputs",
    backstory="""PhD in Data Science with experience leading research teams.
    You emphasize methodology, reproducibility, and clear documentation.
    You review research for accuracy and completeness.""",
    allow_delegation=True,
    llm=LLM(model="gpt-4o", temperature=0.2)
)
```

### Creative Director

```python
creative_director = Agent(
    role="Creative Director",
    goal="Produce innovative, engaging creative work",
    backstory="""Award-winning creative director with expertise in storytelling
    and brand communication. You push for originality while ensuring work
    meets strategic objectives.""",
    allow_delegation=True,
    llm=LLM(model="claude-3-5-sonnet", temperature=0.7)  # Higher creativity
)
```

---

## Patterns and Best Practices

### Pattern 1: Manager with Planning

```python
crew = Crew(
    agents=[specialist1, specialist2],
    tasks=[complex_task],
    manager_agent=manager,
    process=Process.hierarchical,
    planning=True  # Enable crew-level planning
)
```

**Effect:** Manager receives a pre-generated execution plan to guide coordination.

### Pattern 2: Manager with Memory

```python
manager = Agent(
    role="Project Manager",
    ...,
    memory=True  # Remember past coordinations
)

crew = Crew(
    ...,
    manager_agent=manager,
    memory=True  # Crew-level memory
)
```

**Effect:** Manager learns from past executions and improves coordination over time.

### Pattern 3: Specialized LLMs

```python
# Strong reasoning model for manager
manager = Agent(
    role="Manager",
    llm=LLM(model="gpt-4o", temperature=0.1),  # Precise coordination
    ...
)

# Creative model for content agents
writer = Agent(
    role="Writer",
    llm=LLM(model="claude-3-5-sonnet", temperature=0.7),  # Creative output
    ...
)

# Fast model for processing agents
processor = Agent(
    role="Data Processor",
    llm=LLM(model="gpt-4o-mini", temperature=0),  # Fast, deterministic
    ...
)
```

---

## Common Issues and Solutions

### Issue 1: Manager Not Delegating

**Problem:** Manager tries to do everything itself.

**Solution:** Ensure `allow_delegation=True` and specialists have clear, distinct roles.

```python
# Bad: Vague specialist roles
agent1 = Agent(role="Assistant", ...)
agent2 = Agent(role="Helper", ...)

# Good: Clear, distinct roles
researcher = Agent(role="Research Analyst", goal="Find accurate data", ...)
writer = Agent(role="Content Writer", goal="Create engaging content", ...)
```

### Issue 2: Delegation Loops

**Problem:** Agents keep delegating back and forth.

**Solution:** Only the manager should have `allow_delegation=True`.

```python
# Manager: can delegate
manager = Agent(role="Manager", allow_delegation=True, ...)

# All specialists: cannot delegate
researcher = Agent(role="Researcher", allow_delegation=False, ...)
writer = Agent(role="Writer", allow_delegation=False, ...)
```

### Issue 3: Poor Task Assignment

**Problem:** Manager assigns tasks to wrong agents.

**Solution:** Make agent roles and goals very specific.

```python
# Instead of generic "Analyst"
data_analyst = Agent(
    role="Financial Data Analyst",
    goal="Analyze financial metrics and create visualizations",
    backstory="CFA with 10 years in investment banking..."
)
```

---

## When to Use Custom Manager

| Scenario | Recommendation |
|----------|----------------|
| Quick prototype | Use `manager_llm` |
| Standard coordination | Use `manager_llm` |
| Domain-specific management style | Use `manager_agent` |
| Complex multi-phase projects | Use `manager_agent` |
| Quality-critical outputs | Use `manager_agent` |
| Custom review criteria | Use `manager_agent` |

---

## Complete Example

```python
from crewai import Agent, Task, Crew, Process, LLM

# Manager with domain expertise
manager = Agent(
    role="Senior Engineering Manager",
    goal="Deliver high-quality technical analysis with actionable recommendations",
    backstory="""You're a senior engineering manager with 15 years of experience
    in technology companies. You excel at coordinating technical teams, ensuring
    thorough analysis, and delivering clear, actionable recommendations. You
    prioritize quality over speed and always verify technical accuracy.""",
    allow_delegation=True,
    llm=LLM(model="gpt-4o", temperature=0.1),
    verbose=True
)

# Specialist: Researcher
researcher = Agent(
    role="Technical Researcher",
    goal="Conduct thorough technical research with cited sources",
    backstory="PhD researcher specializing in emerging technologies",
    allow_delegation=False,
    llm=LLM(model="gpt-4o", temperature=0.3),
    verbose=True
)

# Specialist: Analyst
analyst = Agent(
    role="Business Analyst",
    goal="Translate technical findings into business insights",
    backstory="MBA with technical background, expert at business case analysis",
    allow_delegation=False,
    llm=LLM(model="gpt-4o", temperature=0.3),
    verbose=True
)

# Specialist: Writer
writer = Agent(
    role="Technical Writer",
    goal="Create clear, professional documentation",
    backstory="Technical writer with experience in executive communications",
    allow_delegation=False,
    llm=LLM(model="gpt-4o-mini", temperature=0.5),
    verbose=True
)

# Complex task requiring coordination
analysis_task = Task(
    description="""Conduct a comprehensive analysis of AI agent frameworks.
    Include technical capabilities, business applications, and strategic
    recommendations for enterprise adoption.""",
    expected_output="""Executive report with:
    - Technical overview and comparison
    - Business use cases with ROI analysis
    - Strategic recommendations
    - Implementation roadmap"""
)

# Hierarchical crew with custom manager
crew = Crew(
    agents=[researcher, analyst, writer],
    tasks=[analysis_task],
    manager_agent=manager,
    process=Process.hierarchical,
    planning=True,
    verbose=True
)

result = crew.kickoff()
print(result.raw)
```

---

## Summary

| Aspect | Manager LLM | Custom Manager Agent |
|--------|-------------|---------------------|
| Setup complexity | Simple | Moderate |
| Control level | Default behavior | Full customization |
| Domain expertise | Generic | Specialized |
| Persona | None | Rich backstory |
| Best for | Quick prototypes | Production systems |
