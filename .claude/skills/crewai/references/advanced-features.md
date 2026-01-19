# Advanced Features: Guardrails, Memory, Reasoning, and HITL

This reference covers advanced CrewAI features for building production-grade agent systems.

## Guardrails: Output Validation

Guardrails validate task outputs and trigger re-execution if validation fails.

### Function-Based Guardrails

Define custom validation logic:

```python
def validate_length(output: str) -> tuple[bool, str]:
    """Validate output meets minimum length."""
    word_count = len(output.split())
    if word_count < 500:
        return (False, f"Output too short: {word_count} words. Need at least 500.")
    return (True, output)

def validate_format(output: str) -> tuple[bool, str]:
    """Validate output contains required sections."""
    required = ["## Summary", "## Analysis", "## Conclusion"]
    missing = [s for s in required if s not in output]
    if missing:
        return (False, f"Missing required sections: {missing}")
    return (True, output)

task = Task(
    description="Write a comprehensive analysis...",
    expected_output="Detailed markdown report with sections",
    guardrails=[validate_length, validate_format],
    guardrail_max_retries=3,
    agent=analyst
)
```

**Return Format:**
- `(True, output)` - Validation passed, use this output
- `(False, "error message")` - Validation failed, retry with error context

### LLM-Based Guardrails

Use natural language descriptions for semantic validation:

```python
task = Task(
    description="Write marketing copy for the product...",
    expected_output="Engaging marketing copy",
    guardrails=[
        validate_length,  # Function guardrail
        "Ensure the content is professional and free of jargon",  # LLM
        "Verify all product claims are factual and not misleading",  # LLM
        "Check that the tone matches our brand voice: friendly but authoritative"  # LLM
    ],
    guardrail_max_retries=3,
    agent=writer
)
```

**How LLM Guardrails Work:**
1. Task completes with output
2. Each guardrail description is evaluated by LLM
3. LLM determines if output meets criteria
4. If any fail, agent retries with feedback

### Guardrail Patterns

#### Pattern 1: Structured Output Validation

```python
from pydantic import BaseModel, validator

class Report(BaseModel):
    title: str
    findings: list[str]
    confidence: float

    @validator('findings')
    def validate_findings(cls, v):
        if len(v) < 3:
            raise ValueError("Must have at least 3 findings")
        return v

    @validator('confidence')
    def validate_confidence(cls, v):
        if not 0 <= v <= 1:
            raise ValueError("Confidence must be between 0 and 1")
        return v

def validate_report_structure(output: str) -> tuple[bool, str]:
    """Validate output can be parsed as Report."""
    try:
        import json
        data = json.loads(output)
        Report(**data)
        return (True, output)
    except Exception as e:
        return (False, f"Invalid report structure: {str(e)}")

task = Task(
    description="Analyze the data and produce findings...",
    expected_output="JSON report with title, findings, and confidence",
    output_json=Report,
    guardrails=[validate_report_structure],
    agent=analyst
)
```

#### Pattern 2: Multi-Stage Validation

```python
def validate_completeness(output: str) -> tuple[bool, str]:
    """First pass: check all sections exist."""
    sections = ["Introduction", "Analysis", "Conclusion"]
    for section in sections:
        if section not in output:
            return (False, f"Missing section: {section}")
    return (True, output)

def validate_citations(output: str) -> tuple[bool, str]:
    """Second pass: check citations are present."""
    if "[Source:" not in output:
        return (False, "Output must include source citations")
    return (True, output)

task = Task(
    description="Research and write report...",
    expected_output="Comprehensive report with citations",
    guardrails=[
        validate_completeness,  # Structure first
        validate_citations,     # Then content quality
        "Ensure all claims are supported by evidence"  # Semantic check
    ],
    guardrail_max_retries=5,
    agent=researcher
)
```

#### Pattern 3: Domain-Specific Validation

```python
def validate_sql_syntax(output: str) -> tuple[bool, str]:
    """Validate SQL query syntax."""
    import sqlparse
    try:
        parsed = sqlparse.parse(output)
        if not parsed or not parsed[0].tokens:
            return (False, "Could not parse SQL query")
        return (True, output)
    except Exception as e:
        return (False, f"SQL syntax error: {str(e)}")

def validate_no_dangerous_sql(output: str) -> tuple[bool, str]:
    """Security check for SQL queries."""
    dangerous = ["DROP", "DELETE", "TRUNCATE", "ALTER"]
    upper_output = output.upper()
    for keyword in dangerous:
        if keyword in upper_output:
            return (False, f"Dangerous SQL keyword detected: {keyword}")
    return (True, output)

task = Task(
    description="Generate SQL query to...",
    expected_output="Safe SELECT query",
    guardrails=[validate_sql_syntax, validate_no_dangerous_sql],
    agent=sql_generator
)
```

---

## Memory: Learning and Context

Memory enables agents to learn from past interactions and maintain context across executions.

### Memory Types

| Type | Scope | Purpose |
|------|-------|---------|
| **Short-term** | Current execution | Recent context and decisions |
| **Long-term** | Across executions | Historical results and learnings |
| **Entity** | Across executions | Recognition of key entities |

### Enabling Memory

#### Basic Memory

```python
crew = Crew(
    agents=[researcher, writer],
    tasks=[...],
    memory=True,  # Enables all memory types
    verbose=True
)
```

#### With Custom Embedder

```python
crew = Crew(
    agents=[...],
    tasks=[...],
    memory=True,
    embedder={
        "provider": "openai",
        "config": {"model": "text-embedding-3-small"}
    }
)
```

### Memory Components

#### Short-term Memory
Maintains context during current execution.

```python
# Automatically enabled with memory=True
# Agents can reference earlier task outputs
# No additional configuration needed
```

#### Long-term Memory
Stores results in SQLite for future reference.

```python
# Default storage: ~/.crewai/memory/long_term_memory.db
# Agents can recall past execution patterns
# Improves performance on similar tasks over time
```

#### Entity Memory
Tracks important entities across interactions.

```python
# Recognizes: people, organizations, concepts
# Builds entity relationships over time
# Helps maintain consistency in references
```

### Memory Best Practices

1. **Enable for recurring tasks** - Long-term memory improves performance on similar work
2. **Use with planning** - Memory helps planning by recalling past strategies
3. **Monitor storage** - Long-term memory grows over time
4. **Clear when needed** - Reset memory for fresh starts

```python
# Clearing memory (if needed)
import shutil
shutil.rmtree("~/.crewai/memory/", ignore_errors=True)
```

---

## Reasoning: Pre-execution Planning

Reasoning enables agents to create detailed execution plans before starting work.

### Enabling Reasoning

```python
strategic_agent = Agent(
    role="Strategic Analyst",
    goal="Develop comprehensive analysis plans",
    backstory="Expert at breaking down complex problems",
    reasoning=True,
    max_reasoning_attempts=3  # Retries if plan isn't satisfactory
)
```

### How Reasoning Works

1. **Plan Generation**: Agent creates step-by-step execution plan
2. **Self-Evaluation**: Agent assesses if plan is complete and logical
3. **Refinement**: If unsatisfied, agent refines the plan
4. **Execution**: Once confident, agent executes the plan

### Reasoning Output

```
[Reasoning] Creating execution plan...
Step 1: Gather data from primary sources
Step 2: Validate data quality and completeness
Step 3: Perform statistical analysis
Step 4: Identify patterns and anomalies
Step 5: Formulate conclusions with confidence levels
Step 6: Document methodology and limitations

[Self-Assessment] Plan confidence: 85%
Proceeding with execution...
```

### When to Use Reasoning

| Scenario | Use Reasoning? |
|----------|---------------|
| Complex, multi-step analysis | Yes |
| Simple data retrieval | No |
| Strategic planning tasks | Yes |
| Quick lookups | No |
| Novel or ambiguous problems | Yes |
| Routine, well-defined tasks | No |

### Reasoning with Planning

Combine agent reasoning with crew planning:

```python
strategic_agent = Agent(
    role="Strategist",
    reasoning=True,  # Agent-level planning
    ...
)

crew = Crew(
    agents=[strategic_agent, executor],
    tasks=[...],
    planning=True,  # Crew-level planning
    planning_llm=LLM(model="gpt-4o")
)
```

**Effect:**
1. Crew planner creates overall task breakdown
2. Each reasoning agent creates detailed execution plan
3. Double-layered planning for maximum thoroughness

---

## Human-in-the-Loop (HITL)

HITL allows human review and intervention during crew execution.

### Task-Level Human Input

```python
critical_task = Task(
    description="Draft legal contract for client...",
    expected_output="Complete legal contract",
    human_input=True,  # Requires human approval
    agent=legal_agent
)
```

**Flow:**
1. Agent completes task
2. Output presented to human
3. Human reviews and provides feedback
4. Agent incorporates feedback (if any)
5. Process continues or iterates

### HITL Patterns

#### Pattern 1: Approval Gate

```python
draft_task = Task(
    description="Create initial draft...",
    expected_output="Draft document",
    agent=writer
)

review_task = Task(
    description="Present draft for review and incorporate feedback",
    expected_output="Approved final document",
    human_input=True,  # Human approval gate
    context=[draft_task],
    agent=editor
)
```

#### Pattern 2: Iterative Refinement

```python
def create_review_task(iteration: int) -> Task:
    return Task(
        description=f"""
        Present the current version for human review.
        This is iteration {iteration} of the refinement process.
        Incorporate all feedback from the reviewer.
        """,
        expected_output="Revised version incorporating feedback",
        human_input=True,
        agent=refiner
    )

# In a Flow, create multiple review checkpoints
```

#### Pattern 3: Conditional HITL

```python
class ReviewFlow(Flow[ReviewState]):
    @start()
    def generate_draft(self):
        draft_crew = Crew(...)
        result = draft_crew.kickoff()
        self.state.draft = result.raw
        self.state.confidence = extract_confidence(result.raw)
        return result.raw

    @router(generate_draft)
    def route_by_confidence(self):
        if self.state.confidence > 0.9:
            return "auto_approve"
        return "human_review"

    @listen("human_review")
    def request_human_approval(self):
        # Trigger HITL process
        review_crew = Crew(
            tasks=[Task(..., human_input=True)]
        )
        return review_crew.kickoff()

    @listen("auto_approve")
    def auto_publish(self):
        return "Published automatically"
```

### HITL with Flows and Persistence

For asynchronous human review:

```python
from crewai.flow.flow import Flow, start, listen
from crewai.flow.persistence import persist
from pydantic import BaseModel

class ApprovalState(BaseModel):
    draft: str = ""
    status: str = "pending"
    approved: bool = False
    feedback: str = ""

@persist()  # Save state between sessions
class ApprovalFlow(Flow[ApprovalState]):
    @start()
    def generate_draft(self):
        # Generate draft
        self.state.draft = "Generated content..."
        self.state.status = "awaiting_approval"
        return self.state.draft

    @listen(generate_draft)
    @persist()  # Persist after this step
    def await_approval(self, draft):
        # Flow pauses here
        # External system updates state and calls flow.resume()
        return draft

    @router(await_approval)
    def check_approval(self):
        if self.state.approved:
            return "approved"
        return "revision_needed"

    @listen("approved")
    def publish(self):
        return "Published!"

    @listen("revision_needed")
    def revise(self):
        # Incorporate feedback and regenerate
        return "Revising with feedback..."

# External system updates:
# flow.state.approved = True
# flow.state.feedback = "Looks good!"
# flow.resume()
```

---

## Crew Planning

Crew-level planning creates a coordinated execution strategy.

### Enabling Planning

```python
crew = Crew(
    agents=[researcher, analyst, writer],
    tasks=[research_task, analysis_task, writing_task],
    planning=True,
    planning_llm=LLM(model="gpt-4o", temperature=0.1)  # Low temp for precision
)
```

### How Planning Works

1. **AgentPlanner** analyzes all tasks and agents
2. Creates step-by-step execution plan
3. Plan is added to each task's context
4. Agents reference plan during execution

### Planning Output Example

```
[AgentPlanner] Creating execution plan...

Execution Plan:
1. Research Phase (Researcher Agent)
   - Query primary sources for {topic}
   - Compile key findings and statistics
   - Validate data accuracy

2. Analysis Phase (Analyst Agent)
   - Review research findings
   - Identify patterns and trends
   - Assess reliability of sources
   - Generate confidence scores

3. Writing Phase (Writer Agent)
   - Structure report following template
   - Incorporate analysis findings
   - Add executive summary
   - Review for clarity and completeness

Dependencies:
- Analysis depends on Research completion
- Writing depends on Analysis completion
```

### Planning Best Practices

1. **Use for complex workflows** - Multiple agents and dependencies
2. **Choose planning LLM wisely** - Higher capability for complex plans
3. **Lower temperature** - More deterministic planning
4. **Combine with agent reasoning** - Double-layer planning

---

## Training and Testing

### Training Agents

Train agents with human feedback:

```bash
crewai train -n 5  # 5 training iterations
```

**Process:**
1. Run crew execution
2. Human reviews output
3. Human provides feedback
4. Agent incorporates feedback
5. Repeat for n iterations

**Result:** Agent behavior improves through feedback loop.

### Testing Crews

```bash
crewai test
```

**Metrics Collected:**
- Execution time per task
- Token usage per agent
- Task success rates
- Output quality scores

### Performance Optimization

```python
# Monitor token usage
result = crew.kickoff()
print(f"Total tokens: {result.token_usage}")

# Per-agent tracking
for task_output in result.tasks_output:
    print(f"{task_output.agent}: {task_output.raw[:100]}...")
```

---

## Advanced Integration Patterns

### Pattern 1: Multi-Crew Orchestration with Guardrails

```python
class QualityControlledPipeline(Flow[PipelineState]):
    @start()
    def research_phase(self):
        research_crew = Crew(
            agents=[researcher],
            tasks=[Task(
                ...,
                guardrails=[validate_sources, "Ensure factual accuracy"]
            )]
        )
        return research_crew.kickoff()

    @listen(research_phase)
    def analysis_phase(self, research):
        analysis_crew = Crew(
            agents=[analyst],
            tasks=[Task(
                ...,
                guardrails=[validate_statistics, validate_conclusions]
            )]
        )
        return analysis_crew.kickoff(inputs={"research": research})
```

### Pattern 2: Memory-Enhanced Learning

```python
# First run - learning
crew = Crew(
    agents=[researcher, writer],
    tasks=[...],
    memory=True,
    verbose=True
)
result1 = crew.kickoff(inputs={"topic": "AI Agents"})

# Second run - same crew remembers patterns
result2 = crew.kickoff(inputs={"topic": "Machine Learning"})
# Performance typically improves on similar tasks
```

### Pattern 3: Full Production Setup

```python
from crewai import Agent, Task, Crew, Process, LLM
from crewai.flow.flow import Flow, start, listen, router
from crewai.flow.persistence import persist

@persist()
class ProductionWorkflow(Flow[WorkflowState]):
    @start()
    def intake(self):
        # Validate and prepare input
        return self.state.input_data

    @listen(intake)
    def process(self, data):
        processing_crew = Crew(
            agents=[
                Agent(
                    role="Processor",
                    reasoning=True,  # Agent planning
                    ...
                )
            ],
            tasks=[
                Task(
                    ...,
                    guardrails=[validate_output],  # Quality check
                    human_input=False
                )
            ],
            memory=True,  # Learn from executions
            planning=True,  # Crew planning
            planning_llm=LLM(model="gpt-4o")
        )
        return processing_crew.kickoff(inputs={"data": data})

    @router(process)
    def quality_gate(self):
        if self.state.confidence > 0.9:
            return "auto_complete"
        return "human_review"

    @listen("human_review")
    @persist()
    def await_review(self):
        # HITL checkpoint
        self.state.status = "awaiting_review"
        return self.state.output

    @listen("auto_complete")
    def finalize(self):
        return "Completed"
```

---

## Best Practices Summary

### Guardrails
1. **Layer validation** - Function guardrails for structure, LLM for semantics
2. **Set retry limits** - Prevent infinite loops
3. **Clear error messages** - Help agents understand failures
4. **Test independently** - Verify guardrails work before integrating

### Memory
1. **Enable for learning** - Recurring or similar tasks
2. **Monitor growth** - Long-term storage expands
3. **Use with planning** - Memory enhances planning quality

### Reasoning
1. **Complex tasks only** - Overhead for simple tasks
2. **Set attempt limits** - Bound planning iterations
3. **Combine with crew planning** - Layered approach

### HITL
1. **Strategic placement** - Critical decision points
2. **Use persistence** - Enable async review
3. **Clear handoffs** - Explicit human/agent boundaries
4. **Feedback loops** - Training integration

### Planning
1. **Complex workflows** - Multiple agents/dependencies
2. **Low temperature** - Deterministic plans
3. **Capable LLM** - Quality planning requires reasoning
