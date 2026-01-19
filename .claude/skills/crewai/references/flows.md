# Flows: Precision Orchestration Guide

This reference provides comprehensive documentation for CrewAI Flows, including state management, decorators, routing, and integration with Crews.

## What are Flows?

Flows provide a structured way to build workflows that require precise control, conditional logic, and state management. While Crews excel at autonomous collaboration, Flows offer deterministic, procedural orchestration.

### Crews vs Flows

| Crews | Flows |
|-------|-------|
| Autonomous collaboration | Controlled orchestration |
| Creative problem-solving | Deterministic execution |
| Agent-driven decisions | Code-driven decisions |
| Ambiguous tasks | Structured workflows |
| Exploratory | Precise |

**Analogy:**
- **Crew** = Team of specialists collaborating freely
- **Flow** = ERP system with business rules and routing

**Rule:** Use Crews for autonomy and exploration; use Flows for precision and control.

---

## Flow Architecture

### Basic Flow Structure

```python
from crewai.flow.flow import Flow, start, listen
from pydantic import BaseModel

class MyState(BaseModel):
    input_data: str = ""
    result: str = ""

class MyFlow(Flow[MyState]):
    @start()
    def begin(self):
        self.state.input_data = "Starting..."
        return "initialized"

    @listen(begin)
    def process(self, previous_result):
        self.state.result = f"Processed: {previous_result}"
        return self.state.result

# Execute
flow = MyFlow()
result = flow.kickoff()
```

### Flow Execution

```python
# Standard execution
result = flow.kickoff()

# With initial state
result = flow.kickoff(inputs={"input_data": "custom input"})

# Visualize flow
flow.plot("flow_diagram")  # Generates PNG visualization
```

---

## Core Decorators

### @start()
Marks the entry point of the flow. Must have exactly one start method.

```python
class MyFlow(Flow):
    @start()
    def initialize(self):
        print("Flow starting...")
        return "initial_value"
```

**Conditional Start:**
```python
@start("method_name")  # Start after specific method
def conditional_start(self):
    ...
```

### @listen()
Defines a method that executes when another method completes.

**Listen to method directly:**
```python
@listen(initialize)
def next_step(self, previous_result):
    return f"Received: {previous_result}"
```

**Listen to method by name:**
```python
@listen("initialize")
def next_step(self, previous_result):
    return f"Received: {previous_result}"
```

**Listen to multiple methods (OR logic):**
```python
from crewai.flow.flow import or_

@listen(or_(method_a, method_b))
def handle_either(self, result):
    # Runs when EITHER method_a OR method_b completes
    return result
```

**Listen to multiple methods (AND logic):**
```python
from crewai.flow.flow import and_

@listen(and_(method_a, method_b))
def handle_both(self, results):
    # Runs when BOTH method_a AND method_b complete
    return results
```

### @router()
Enables conditional branching based on method return value.

```python
class RoutingFlow(Flow):
    @start()
    def evaluate(self):
        score = calculate_score()
        self.state.score = score
        return score

    @router(evaluate)
    def route_decision(self):
        if self.state.score > 80:
            return "high_priority"
        elif self.state.score > 50:
            return "medium_priority"
        return "low_priority"

    @listen("high_priority")
    def handle_high(self):
        return "Escalated to senior team"

    @listen("medium_priority")
    def handle_medium(self):
        return "Standard processing"

    @listen("low_priority")
    def handle_low(self):
        return "Queued for later"
```

**Important:** Router return values become route names that @listen decorators can reference.

---

## State Management

### Unstructured State (Dictionary-like)

Flexible, good for prototyping:

```python
class FlexibleFlow(Flow):
    @start()
    def init(self):
        self.state["counter"] = 0
        self.state["data"] = []
        return "initialized"

    @listen(init)
    def process(self, _):
        self.state["counter"] += 1
        self.state["data"].append("item")
        return self.state["counter"]
```

### Structured State (Pydantic)

Type-safe, recommended for production:

```python
from pydantic import BaseModel
from typing import List, Optional

class WorkflowState(BaseModel):
    user_id: str = ""
    items: List[str] = []
    total: float = 0.0
    status: str = "pending"
    error: Optional[str] = None

class TypedFlow(Flow[WorkflowState]):
    @start()
    def init(self):
        self.state.user_id = "user_123"
        self.state.status = "initialized"
        return "ready"

    @listen(init)
    def process(self, _):
        self.state.items.append("new_item")
        self.state.total = len(self.state.items) * 10.0
        self.state.status = "processed"
        return self.state.total
```

**Benefits of Structured State:**
- Type validation
- IDE autocompletion
- Runtime type checking
- Documentation through schema

### State Comparison

| Aspect | Unstructured | Structured |
|--------|--------------|------------|
| Access | `self.state["key"]` | `self.state.attribute` |
| Type Safety | None | Full |
| Flexibility | High | Moderate |
| Use Case | Prototyping | Production |

---

## State Persistence

### @persist() Decorator

Save flow state automatically for recovery and resumption:

```python
from crewai.flow.flow import Flow, start, listen
from crewai.flow.persistence import persist
from pydantic import BaseModel

class ProcessState(BaseModel):
    step: int = 0
    data: str = ""

@persist()  # Persists entire flow state
class PersistentFlow(Flow[ProcessState]):
    @start()
    def step_one(self):
        self.state.step = 1
        self.state.data = "Step 1 complete"
        return "step_1_done"

    @listen(step_one)
    def step_two(self, _):
        self.state.step = 2
        self.state.data = "Step 2 complete"
        return "step_2_done"

# First run
flow1 = PersistentFlow()
flow1.kickoff()  # State saved to SQLite

# Later run - state is restored
flow2 = PersistentFlow()
# flow2.state already has previous values
```

**Persistence on specific methods:**
```python
class SelectivePersist(Flow[ProcessState]):
    @start()
    def init(self):
        return "initialized"

    @listen(init)
    @persist()  # Only persist after this method
    def critical_step(self, _):
        self.state.data = "critical data"
        return "critical_done"
```

**Use Cases:**
- Long-running workflows
- Human-in-the-loop processes
- Crash recovery
- Resumable pipelines

---

## Integrating Crews with Flows

### Basic Integration

```python
from crewai.flow.flow import Flow, start, listen
from crewai import Agent, Crew, Task, Process
from pydantic import BaseModel

class ResearchState(BaseModel):
    topic: str = ""
    research: str = ""
    article: str = ""

class ResearchFlow(Flow[ResearchState]):
    @start()
    def get_topic(self):
        self.state.topic = "AI Agents in 2025"
        return self.state.topic

    @listen(get_topic)
    def research_phase(self, topic):
        researcher = Agent(
            role="Research Analyst",
            goal=f"Research {topic} thoroughly",
            backstory="Expert researcher with 10 years experience"
        )

        research_task = Task(
            description=f"Research {topic} and compile findings",
            expected_output="Comprehensive research notes",
            agent=researcher
        )

        crew = Crew(
            agents=[researcher],
            tasks=[research_task],
            process=Process.sequential
        )

        result = crew.kickoff()
        self.state.research = result.raw
        return result.raw

    @listen(research_phase)
    def writing_phase(self, research):
        writer = Agent(
            role="Content Writer",
            goal="Create engaging articles",
            backstory="Skilled technical writer"
        )

        writing_task = Task(
            description=f"Write article based on: {research}",
            expected_output="1000-word article in markdown",
            agent=writer
        )

        crew = Crew(
            agents=[writer],
            tasks=[writing_task]
        )

        result = crew.kickoff()
        self.state.article = result.raw
        return result.raw

# Execute
flow = ResearchFlow()
result = flow.kickoff()
print(flow.state.article)
```

### Advanced: Multi-Crew Orchestration with Routing

```python
class AnalysisPipeline(Flow[AnalysisState]):
    @start()
    def collect_data(self):
        data_crew = Crew(agents=[...], tasks=[...])
        result = data_crew.kickoff()
        self.state.data = result.raw
        return result.raw

    @listen(collect_data)
    def analyze(self, data):
        analysis_crew = Crew(agents=[...], tasks=[...])
        result = analysis_crew.kickoff(inputs={"data": data})
        self.state.confidence = extract_confidence(result.raw)
        return result.raw

    @router(analyze)
    def route_by_confidence(self):
        if self.state.confidence > 0.8:
            return "high_confidence"
        elif self.state.confidence > 0.5:
            return "medium_confidence"
        return "low_confidence"

    @listen("high_confidence")
    def execute_strategy(self):
        execution_crew = Crew(agents=[...], tasks=[...])
        return execution_crew.kickoff()

    @listen("medium_confidence")
    def request_review(self):
        review_crew = Crew(agents=[...], tasks=[...])
        return review_crew.kickoff()

    @listen("low_confidence")
    def gather_more_data(self):
        # Loop back or escalate
        return "Need more data"
```

---

## Common Patterns

### Pattern 1: Validation Pipeline

```python
class ValidationFlow(Flow[ValidationState]):
    @start()
    def receive_input(self):
        return self.state.input_data

    @listen(receive_input)
    def validate(self, data):
        is_valid = perform_validation(data)
        self.state.is_valid = is_valid
        return is_valid

    @router(validate)
    def route_validation(self):
        return "valid" if self.state.is_valid else "invalid"

    @listen("valid")
    def process_valid(self):
        return "Processing valid data..."

    @listen("invalid")
    def handle_invalid(self):
        return "Data validation failed"
```

### Pattern 2: Retry with Exponential Backoff

```python
class RetryFlow(Flow[RetryState]):
    @start()
    def attempt_operation(self):
        try:
            result = risky_operation()
            self.state.success = True
            return result
        except Exception as e:
            self.state.attempts += 1
            self.state.last_error = str(e)
            self.state.success = False
            return None

    @router(attempt_operation)
    def check_result(self):
        if self.state.success:
            return "success"
        elif self.state.attempts < 3:
            return "retry"
        return "failed"

    @listen("retry")
    def retry_with_delay(self):
        import time
        delay = 2 ** self.state.attempts
        time.sleep(delay)
        return self.attempt_operation()

    @listen("success")
    def handle_success(self):
        return f"Operation succeeded"

    @listen("failed")
    def handle_failure(self):
        return f"Failed after {self.state.attempts} attempts"
```

### Pattern 3: Parallel Processing

```python
class ParallelFlow(Flow[ParallelState]):
    @start()
    def initialize(self):
        return "ready"

    @listen(initialize)
    def task_a(self, _):
        # Runs concurrently with task_b
        return "A complete"

    @listen(initialize)
    def task_b(self, _):
        # Runs concurrently with task_a
        return "B complete"

    @listen(and_(task_a, task_b))
    def combine_results(self, results):
        # Waits for both A and B
        return f"Combined: {results}"
```

### Pattern 4: Human-in-the-Loop

```python
class HITLFlow(Flow[HITLState]):
    @start()
    def generate_draft(self):
        crew = Crew(agents=[writer], tasks=[draft_task])
        result = crew.kickoff()
        self.state.draft = result.raw
        return result.raw

    @listen(generate_draft)
    @persist()  # Save state for later resumption
    def await_approval(self, draft):
        # Flow pauses here
        # External system calls flow.resume() with approval
        self.state.status = "awaiting_approval"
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
        # Go back to generation with feedback
        revision_crew = Crew(...)
        return revision_crew.kickoff(inputs={"feedback": self.state.feedback})
```

---

## Best Practices

### State Management
1. **Use structured state** for production flows
2. **Persist critical checkpoints** for long-running flows
3. **Keep state minimal** - only what's needed between steps

### Flow Design
1. **Single responsibility** - each method does one thing
2. **Clear routing logic** - explicit conditions
3. **Error handling** - use routers for error paths
4. **Visualization** - use `flow.plot()` to verify flow structure

### Crews Integration
1. **Crews for intelligence** - let agents handle complex reasoning
2. **Flows for control** - manage routing and state
3. **Pass state as inputs** - `crew.kickoff(inputs=self.state.dict())`
4. **Store results in state** - `self.state.result = crew_result.raw`

### Testing
1. **Test state transitions** - verify state changes correctly
2. **Test routing** - ensure all paths work
3. **Mock crews** - isolate flow logic from agent behavior
4. **Use flow.plot()** - visual verification of structure
