"""
Basic Sequential Crew Example
=============================

This example demonstrates a simple two-agent crew with sequential processing.
Tasks execute in order, with output from each task flowing to the next.

Run: python basic-crew.py
"""

from crewai import Agent, Task, Crew, Process

# --- Agents ---

researcher = Agent(
    role="Research Analyst",
    goal="Find accurate and comprehensive information on the given topic",
    backstory="""You are an experienced research analyst with a keen eye for
    detail. You excel at finding relevant information from various sources
    and synthesizing it into clear, actionable insights. You always cite
    your sources and distinguish between facts and opinions.""",
    verbose=True
)

writer = Agent(
    role="Content Writer",
    goal="Create engaging, well-structured content that educates readers",
    backstory="""You are a skilled technical writer who specializes in making
    complex topics accessible to a broad audience. You focus on clarity,
    accuracy, and engagement. Your writing is concise yet comprehensive.""",
    verbose=True
)

# --- Tasks ---
# Following the 80/20 rule: Most effort goes into task design

research_task = Task(
    description="""
    Research {topic} thoroughly.

    Focus on:
    1. Key concepts and definitions
    2. Current trends and developments
    3. Major players or contributors
    4. Recent news or breakthroughs
    5. Future predictions or implications

    Be thorough but focus on the most relevant and recent information.
    Cite sources where possible.
    """,
    expected_output="""
    A comprehensive research summary in markdown format containing:
    - Executive summary (2-3 sentences)
    - 5-7 key findings, each with supporting evidence
    - List of sources consulted
    - Brief assessment of information reliability

    Format each finding as a bullet point with a clear title and explanation.
    """,
    agent=researcher
)

writing_task = Task(
    description="""
    Using the research findings provided, write an engaging article
    about {topic} for a general technical audience.

    Requirements:
    - Make complex concepts accessible
    - Use examples where helpful
    - Maintain an informative but engaging tone
    - Structure content logically with clear sections
    """,
    expected_output="""
    A well-structured article (600-800 words) in markdown format with:
    - Compelling headline that captures attention
    - Introduction that hooks the reader and previews content
    - 3-4 main sections with descriptive subheadings
    - Practical examples or applications where relevant
    - Conclusion with key takeaways

    Use ## for section headers and maintain consistent formatting.
    """,
    agent=writer,
    context=[research_task]  # Writer receives researcher's output
)

# --- Crew ---

crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, writing_task],
    process=Process.sequential,  # Tasks run in order
    verbose=True
)

# --- Execution ---

if __name__ == "__main__":
    # Run the crew with input
    result = crew.kickoff(inputs={"topic": "AI Agents in 2025"})

    # Access results
    print("\n" + "="*50)
    print("FINAL ARTICLE:")
    print("="*50)
    print(result.raw)

    # Access individual task outputs
    print("\n" + "="*50)
    print("TASK OUTPUTS:")
    print("="*50)
    for i, task_output in enumerate(result.tasks_output):
        print(f"\nTask {i+1} ({task_output.agent}):")
        print(f"Output preview: {task_output.raw[:200]}...")

    # Token usage
    print(f"\nTotal token usage: {result.token_usage}")
