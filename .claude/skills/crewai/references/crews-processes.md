# Crews and Processes: Orchestration Guide

This reference provides comprehensive documentation for configuring Crews and understanding Process types in CrewAI.

## Crews: The Orchestration Layer

A Crew is the organizational unit that brings together Agents and Tasks to achieve a common objective. It defines how the team collaborates and executes work.

### Core Crew Configuration

```python
from crewai import Crew, Process

crew = Crew(
    agents=[agent1, agent2, agent3],
    tasks=[task1, task2, task3],
    process=Process.sequential,
    verbose=True
)

result = crew.kickoff(inputs={"topic": "AI Agents"})
```

### Crew Attributes

#### agents (Required)
List of agents that form the team.

```python
crew = Crew(
    agents=[researcher, writer, editor],
    ...
)
```

#### tasks (Required)
List of tasks to be executed.

```python
crew = Crew(
    tasks=[research_task, writing_task, editing_task],
    ...
)
```

**Note:** Task order matters for Sequential process.

#### process (Default: Sequential)
Execution strategy for the crew.

```python
crew = Crew(
    process=Process.sequential,  # or Process.hierarchical
    ...
)
```

#### verbose
Enable detailed execution logging.

```python
crew = Crew(
    verbose=True,  # See agent reasoning, tool calls, decisions
    ...
)
```

#### memory
Enable crew-wide memory system.

```python
crew = Crew(
    memory=True,  # Short-term, long-term, entity memory
    ...
)
```

**Memory Types:**
- **Short-term**: Context from current execution
- **Long-term**: Results from past executions (SQLite)
- **Entity**: Recognition of key entities across interactions

#### planning
Enable pre-execution planning for the crew.

```python
crew = Crew(
    planning=True,
    planning_llm=LLM(model="gpt-4o"),  # Custom planner LLM
    ...
)
```

**Impact:** An AgentPlanner analyzes crew state and creates step-by-step plan added to each task description.

#### manager_llm (Hierarchical Only)
LLM for the manager in hierarchical process.

```python
crew = Crew(
    process=Process.hierarchical,
    manager_llm=LLM(model="gpt-4o"),
    ...
)
```

#### manager_agent (Hierarchical Only)
Custom manager agent instead of default.

```python
custom_manager = Agent(
    role="Project Manager",
    goal="Coordinate team effectively",
    backstory="Experienced PM with tech background"
)

crew = Crew(
    process=Process.hierarchical,
    manager_agent=custom_manager,
    ...
)
```

#### embedder
Custom embedding configuration for memory/RAG.

```python
crew = Crew(
    embedder={
        "provider": "openai",
        "config": {"model": "text-embedding-3-small"}
    },
    ...
)
```

**Supported Providers:** OpenAI, Azure, Google AI, Cohere, Ollama, HuggingFace, AWS Bedrock, VoyageAI

#### output_log_file
Save execution logs to file.

```python
crew = Crew(
    output_log_file="logs/execution.log",
    ...
)
```

---

## Process Types

### Sequential Process

Tasks execute linearly in the order defined. Output from each task automatically flows as context to the next.

```python
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, writing_task],
    process=Process.sequential
)
```

#### Characteristics
| Aspect | Behavior |
|--------|----------|
| **Coordination** | Predefined, automatic |
| **Agent Assignment** | Fixed, developer-assigned per task |
| **Context Flow** | Previous task output → next task input |
| **Validation** | None between tasks |
| **Best For** | Linear workflows with clear stages |

#### Diagram
```
Task 1 → Task 2 → Task 3 → Result
  ↓        ↓        ↓
Agent A  Agent B  Agent C
```

#### Requirements
- Each task MUST have an assigned agent
- Tasks execute in defined order
- No dynamic task assignment

### Hierarchical Process

A Manager agent coordinates the team, dynamically delegating tasks to the most qualified agents based on their capabilities.

```python
crew = Crew(
    agents=[researcher, writer, analyst],
    tasks=[task1, task2, task3],
    process=Process.hierarchical,
    manager_llm=LLM(model="gpt-4o")
)
```

#### Characteristics
| Aspect | Behavior |
|--------|----------|
| **Coordination** | Dynamic, managed by Manager |
| **Agent Assignment** | Runtime decision by Manager |
| **Context Flow** | Manager controls information flow |
| **Validation** | Manager evaluates and may request corrections |
| **Best For** | Complex, ambiguous problems |

#### Diagram
```
         ┌─────────────┐
         │   Manager   │
         └──────┬──────┘
                │
    ┌───────────┼───────────┐
    ↓           ↓           ↓
┌───────┐  ┌───────┐  ┌───────┐
│Agent A│  │Agent B│  │Agent C│
└───────┘  └───────┘  └───────┘
```

#### Manager Responsibilities
1. **Delegation**: Assigns tasks to best-suited agents
2. **Evaluation**: Reviews task outputs for quality
3. **Correction**: Requests revisions if needed
4. **Coordination**: Manages information flow between agents

#### Configuration Options

**Option 1: Manager LLM (Recommended for most cases)**
```python
crew = Crew(
    process=Process.hierarchical,
    manager_llm=LLM(model="gpt-4o", temperature=0.1)
)
```

**Option 2: Custom Manager Agent**
```python
manager = Agent(
    role="Engineering Manager",
    goal="Deliver high-quality software on time",
    backstory="10 years managing software teams",
    allow_delegation=True
)

crew = Crew(
    process=Process.hierarchical,
    manager_agent=manager
)
```

### Process Selection Guide

| Scenario | Recommended Process |
|----------|---------------------|
| Clear, linear workflow | Sequential |
| Well-defined stages | Sequential |
| Prototyping/testing | Sequential |
| Complex interdependencies | Hierarchical |
| Ambiguous requirements | Hierarchical |
| Quality-critical output | Hierarchical |
| Dynamic task allocation needed | Hierarchical |

**Best Practice:** Start with Sequential to validate workflow logic. Migrate to Hierarchical only when complexity genuinely requires intelligent supervision.

---

## Delegation and Collaboration

### Enabling Delegation

When `allow_delegation=True`, an agent receives two collaboration tools:

```python
coordinator = Agent(
    role="Project Coordinator",
    allow_delegation=True,  # Enables collaboration tools
    ...
)
```

#### Delegate Work Tool
Assign subtasks to team members based on expertise.

```python
# Agent internally uses this to delegate
"I'll delegate the data analysis portion to the Data Analyst agent
who has expertise in statistical methods."
```

#### Ask Question Tool
Query other agents for specific information.

```python
# Agent internally uses this to gather info
"I need to ask the Legal Expert about compliance requirements
before proceeding with the implementation plan."
```

### Strategic Delegation Patterns

#### Pattern 1: Coordinator + Specialists
```python
coordinator = Agent(
    role="Project Manager",
    allow_delegation=True  # Can delegate and ask
)

data_specialist = Agent(
    role="Data Analyst",
    allow_delegation=False  # Focused execution
)

security_specialist = Agent(
    role="Security Expert",
    allow_delegation=False  # Focused execution
)
```

#### Pattern 2: Hierarchical with Delegation
```python
crew = Crew(
    agents=[coordinator, data_specialist, security_specialist],
    tasks=[...],
    process=Process.hierarchical,
    manager_agent=coordinator  # Coordinator as manager
)
```

### Avoiding Delegation Loops

**Problem:** Agents keep delegating to each other without progress.

**Solution:**
1. Disable delegation for specialist agents
2. Only enable for true coordinators
3. Set clear task boundaries
4. Use `max_iter` to limit iterations

```python
# Good: Clear hierarchy
manager = Agent(role="Manager", allow_delegation=True)
worker1 = Agent(role="Analyst", allow_delegation=False)
worker2 = Agent(role="Writer", allow_delegation=False)

# Bad: Everyone can delegate
agent1 = Agent(role="Agent 1", allow_delegation=True)
agent2 = Agent(role="Agent 2", allow_delegation=True)  # Risk of loops
```

---

## Execution Methods

### kickoff()
Standard synchronous execution.

```python
result = crew.kickoff(inputs={"topic": "AI Agents"})
print(result.raw)  # Raw output
print(result.tasks_output)  # Per-task outputs
```

### kickoff_async()
Asynchronous execution.

```python
import asyncio

async def run_crew():
    result = await crew.kickoff_async(inputs={"topic": "AI"})
    return result

result = asyncio.run(run_crew())
```

### kickoff_for_each()
Execute crew for multiple inputs.

```python
inputs = [
    {"topic": "AI"},
    {"topic": "Blockchain"},
    {"topic": "Quantum Computing"}
]

results = crew.kickoff_for_each(inputs=inputs)
for result in results:
    print(result.raw)
```

### kickoff_for_each_async()
Asynchronous batch execution.

```python
async def batch_run():
    results = await crew.kickoff_for_each_async(inputs=inputs)
    return results

results = asyncio.run(batch_run())
```

---

## Crew Output Structure

```python
result = crew.kickoff(inputs={"topic": "AI"})

# Access outputs
result.raw           # Final string output
result.pydantic      # Pydantic model (if output_pydantic used)
result.json_dict     # Dict (if output_json used)
result.tasks_output  # List of TaskOutput objects
result.token_usage   # Token consumption stats

# Per-task outputs
for task_output in result.tasks_output:
    print(task_output.description)
    print(task_output.raw)
    print(task_output.agent)
```

---

## Advanced Patterns

### Multi-Crew Orchestration
Use Flows to coordinate multiple crews:

```python
from crewai.flow.flow import Flow, start, listen

class ResearchPipeline(Flow):
    @start()
    def research_phase(self):
        research_crew = Crew(agents=[...], tasks=[...])
        return research_crew.kickoff(inputs=self.state)

    @listen(research_phase)
    def analysis_phase(self, research_output):
        analysis_crew = Crew(agents=[...], tasks=[...])
        return analysis_crew.kickoff(inputs={"research": research_output})
```

### Dynamic Agent Selection
Create agents based on task requirements:

```python
def create_specialist(domain: str) -> Agent:
    return Agent(
        role=f"{domain} Specialist",
        goal=f"Provide expert analysis in {domain}",
        backstory=f"You are a leading expert in {domain}..."
    )

# Dynamically assemble crew
domains = ["Finance", "Technology", "Legal"]
specialists = [create_specialist(d) for d in domains]

crew = Crew(
    agents=specialists,
    tasks=[...],
    process=Process.hierarchical,
    manager_llm=LLM(model="gpt-4o")
)
```

### Conditional Task Execution
Use task context and async for conditional flows:

```python
validation_task = Task(
    description="Validate the data quality...",
    expected_output="Validation status: PASS or FAIL with details",
    agent=validator
)

processing_task = Task(
    description="Process the validated data...",
    expected_output="Processed data report",
    agent=processor,
    context=[validation_task]  # Only runs after validation
)
```

---

## Best Practices Summary

### Crew Configuration
1. **Start simple** - Begin with Sequential, add complexity as needed
2. **Enable memory** - For multi-turn or learning scenarios
3. **Use planning** - For complex, multi-step workflows
4. **Log execution** - Set `verbose=True` during development

### Process Selection
1. **Sequential first** - Validate logic before adding management
2. **Hierarchical for ambiguity** - When tasks need intelligent routing
3. **Custom managers** - For domain-specific coordination logic

### Delegation
1. **Strategic enabling** - Only for coordinator roles
2. **Disable for specialists** - Prevent loops, ensure focus
3. **Clear boundaries** - Define what can and cannot be delegated

### Execution
1. **Use inputs** - Pass dynamic values via `kickoff(inputs={})`
2. **Batch when possible** - `kickoff_for_each` for multiple runs
3. **Async for performance** - When running multiple crews
