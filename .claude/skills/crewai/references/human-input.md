# Human Input on Execution: Interactive Agent Workflows

This reference provides comprehensive documentation for integrating human input into CrewAI agent execution, enabling human-in-the-loop workflows for complex decision-making.

## Overview

Human input is critical in several agent execution scenarios, allowing agents to request additional information or clarification when necessary. This feature is especially useful in complex decision-making processes or when agents require more details to complete a task effectively.

---

## Basic Human Input

### Enabling Human Input on Tasks

Set the `human_input` flag in the task definition:

```python
from crewai import Agent, Task, Crew

researcher = Agent(
    role="Senior Research Analyst",
    goal="Uncover cutting-edge developments in AI",
    backstory="Expert researcher with deep analytical skills",
    verbose=True
)

# Task with human input required
research_task = Task(
    description="""Conduct a comprehensive analysis of the latest
    advancements in AI in 2025. Identify key trends, breakthrough
    technologies, and potential industry impacts. Compile your
    findings in a detailed report.""",
    expected_output="A comprehensive report on AI advancements",
    agent=researcher,
    human_input=True  # Request human review before finalizing
)
```

### How It Works

1. Agent completes the task
2. Output is presented to the human reviewer
3. Human provides feedback, approval, or requests changes
4. Agent incorporates feedback and finalizes (or iterates)

---

## Human Input Flow

### Standard Flow

```
Agent Execution → Output Generated → Human Review → Feedback → Final Output
```

### Iterative Flow

```
Agent Execution → Output → Human Review → "Needs Changes" →
Agent Revises → Output → Human Review → "Approved" → Final Output
```

---

## Complete Example

```python
import os
from crewai import Agent, Task, Crew
from crewai_tools import SerperDevTool

os.environ["SERPER_API_KEY"] = "Your Key"
os.environ["OPENAI_API_KEY"] = "Your Key"

# Initialize tools
search_tool = SerperDevTool()

# Define agents
researcher = Agent(
    role='Senior Research Analyst',
    goal='Uncover cutting-edge developments in AI and data science',
    backstory="""You are a Senior Research Analyst at a leading tech think tank.
    Your expertise lies in identifying emerging trends and technologies in AI
    and data science. You have a knack for dissecting complex data and
    presenting actionable insights.""",
    verbose=True,
    allow_delegation=False,
    tools=[search_tool]
)

writer = Agent(
    role='Tech Content Strategist',
    goal='Craft compelling content on tech advancements',
    backstory="""You are a renowned Tech Content Strategist, known for your
    insightful and engaging articles on technology and innovation. With a
    deep understanding of the tech industry, you transform complex concepts
    into compelling narratives.""",
    verbose=True,
    allow_delegation=True,
    tools=[search_tool],
    cache=False
)

# Tasks with human input checkpoints
research_task = Task(
    description="""Conduct a comprehensive analysis of the latest advancements
    in AI in 2025. Identify key trends, breakthrough technologies, and
    potential industry impacts. Compile your findings in a detailed report.

    Make sure to check with a human if the draft is good before finalizing.""",
    expected_output='A comprehensive full report on the latest AI advancements',
    agent=researcher,
    human_input=True  # Human reviews research before proceeding
)

writing_task = Task(
    description="""Using the insights from the researcher's report, develop
    an engaging blog post that highlights the most significant AI advancements.
    Your post should be informative yet accessible, catering to a tech-savvy
    audience. Aim for a narrative that captures the essence of these
    breakthroughs and their implications for the future.""",
    expected_output='A compelling 3 paragraphs blog post in markdown format',
    agent=writer,
    human_input=True  # Human reviews final content
)

# Crew with planning enabled
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, writing_task],
    verbose=True,
    memory=True,
    planning=True
)

# Execute with human checkpoints
result = crew.kickoff()
print(result)
```

---

## Human Input Patterns

### Pattern 1: Quality Gate

Use human input as a quality checkpoint before critical outputs:

```python
# Draft phase - no human input
draft_task = Task(
    description="Create initial draft of the proposal",
    expected_output="Draft proposal document",
    agent=writer,
    human_input=False  # Let agent work freely
)

# Review phase - human approval required
final_task = Task(
    description="Finalize the proposal incorporating any feedback",
    expected_output="Final approved proposal",
    agent=writer,
    human_input=True,  # Human must approve final version
    context=[draft_task]
)
```

### Pattern 2: Clarification Requests

Enable human input when tasks require domain knowledge:

```python
analysis_task = Task(
    description="""Analyze the company's financial data and provide
    recommendations. If you need clarification on any business-specific
    terms or context, ask the human reviewer.""",
    expected_output="Financial analysis with actionable recommendations",
    agent=analyst,
    human_input=True  # Human can clarify domain questions
)
```

### Pattern 3: Multi-Stage Review

Multiple human checkpoints throughout a workflow:

```python
# Stage 1: Research with human review
research_task = Task(
    description="Research market trends",
    human_input=True,  # Checkpoint 1
    agent=researcher
)

# Stage 2: Analysis with human review
analysis_task = Task(
    description="Analyze research findings",
    human_input=True,  # Checkpoint 2
    agent=analyst,
    context=[research_task]
)

# Stage 3: Report with human review
report_task = Task(
    description="Create executive report",
    human_input=True,  # Checkpoint 3 (final approval)
    agent=writer,
    context=[analysis_task]
)
```

### Pattern 4: Conditional Human Input

Use Flows for conditional human review based on confidence:

```python
from crewai.flow.flow import Flow, start, listen, router
from pydantic import BaseModel

class ReviewState(BaseModel):
    output: str = ""
    confidence: float = 0.0
    approved: bool = False

class ConditionalReviewFlow(Flow[ReviewState]):
    @start()
    def generate_output(self):
        # Agent generates output with confidence score
        crew = Crew(agents=[agent], tasks=[task])
        result = crew.kickoff()
        self.state.output = result.raw
        self.state.confidence = extract_confidence(result)
        return result

    @router(generate_output)
    def route_by_confidence(self):
        if self.state.confidence > 0.9:
            return "auto_approve"  # High confidence: skip human
        return "human_review"      # Lower confidence: require human

    @listen("human_review")
    def request_human_approval(self):
        # Task with human_input=True
        review_task = Task(
            description="Review and approve the output",
            human_input=True,
            agent=reviewer
        )
        review_crew = Crew(agents=[reviewer], tasks=[review_task])
        return review_crew.kickoff()

    @listen("auto_approve")
    def auto_finalize(self):
        self.state.approved = True
        return self.state.output
```

---

## Best Practices

### When to Use Human Input

| Scenario | Recommendation |
|----------|----------------|
| Critical business decisions | Always enable |
| Legal/compliance content | Always enable |
| Customer-facing content | Enable for final review |
| Internal reports | Optional |
| Data processing | Usually not needed |
| Creative content | Enable for approval |

### Effective Human Input Prompts

**In task description, guide the human interaction:**

```python
task = Task(
    description="""Analyze the sales data and create a forecast.

    Before finalizing, present your analysis to the human reviewer:
    - Highlight key assumptions made
    - Note any data quality issues found
    - Present confidence level for predictions
    - Ask if any adjustments are needed""",
    expected_output="Sales forecast report",
    agent=analyst,
    human_input=True
)
```

### Structuring for Human Review

```python
task = Task(
    description="""Create a marketing campaign proposal.

    Format your output for human review:
    1. Executive Summary (2-3 sentences)
    2. Key Recommendations (bullet points)
    3. Budget Breakdown (table format)
    4. Risk Assessment (high/medium/low)
    5. Questions for Reviewer (if any)""",
    expected_output="Structured marketing proposal",
    agent=marketer,
    human_input=True
)
```

---

## Human Input with Memory and Planning

### Enhanced Human-in-the-Loop

```python
crew = Crew(
    agents=[researcher, analyst, writer],
    tasks=[research_task, analysis_task, report_task],
    verbose=True,
    memory=True,    # Remember feedback for future runs
    planning=True   # Create execution plan (also reviewed by human)
)
```

**Benefits:**
- Memory retains human feedback patterns
- Planning shows execution strategy upfront
- Human can validate approach before execution

---

## Handling Human Feedback

### Agent Response to Feedback

When human provides feedback, the agent:

1. **Incorporates corrections** - Updates output based on specific feedback
2. **Asks clarifying questions** - If feedback is ambiguous
3. **Explains decisions** - Justifies choices if questioned
4. **Iterates** - Produces revised version for re-review

### Example Feedback Flow

```
Agent: Here's my analysis of the market trends...