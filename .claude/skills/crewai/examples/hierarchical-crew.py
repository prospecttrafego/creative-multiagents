"""
Hierarchical Crew Example
=========================

This example demonstrates a hierarchical crew where a Manager agent
coordinates the team, dynamically delegating tasks to specialists.

The Manager:
- Analyzes the overall goal
- Decides which agent is best for each subtask
- Reviews outputs and requests corrections if needed
- Coordinates information flow between agents

Run: python hierarchical-crew.py
"""

from crewai import Agent, Task, Crew, Process, LLM

# --- LLM Configuration ---

# Manager needs strong reasoning capabilities
manager_llm = LLM(model="gpt-4o", temperature=0.1)

# Workers can use faster/cheaper models
worker_llm = LLM(model="gpt-4o-mini", temperature=0.7)

# --- Specialist Agents ---

data_analyst = Agent(
    role="Data Analyst",
    goal="Analyze data and extract meaningful insights",
    backstory="""You are an expert data analyst with strong skills in
    statistical analysis and data interpretation. You excel at finding
    patterns, anomalies, and actionable insights in complex datasets.
    You present findings clearly with supporting evidence.""",
    llm=worker_llm,
    verbose=True
)

market_researcher = Agent(
    role="Market Research Specialist",
    goal="Research market trends and competitive landscape",
    backstory="""You are a seasoned market researcher with experience in
    technology and business sectors. You track industry trends, analyze
    competitor strategies, and identify market opportunities. You provide
    well-sourced, objective assessments.""",
    llm=worker_llm,
    verbose=True
)

strategy_consultant = Agent(
    role="Strategy Consultant",
    goal="Develop actionable strategic recommendations",
    backstory="""You are a senior strategy consultant who helps organizations
    make informed decisions. You synthesize research and analysis into clear
    strategic options, weighing risks and benefits. You focus on practical,
    implementable recommendations.""",
    llm=worker_llm,
    verbose=True
)

# --- Tasks ---
# Note: In hierarchical process, agent assignment is optional
# The Manager decides who handles what

data_analysis_task = Task(
    description="""
    Analyze the provided data or context about {company} and its market position.

    Focus on:
    - Key metrics and performance indicators
    - Trends over time
    - Comparative analysis where data is available
    - Data quality and limitations
    """,
    expected_output="""
    A data analysis report containing:
    - Summary of key metrics (presented in a table if appropriate)
    - 3-5 key insights with supporting data
    - Trend analysis with direction indicators
    - Data reliability assessment
    - Questions for further investigation
    """
)

market_research_task = Task(
    description="""
    Research the market landscape for {company}'s industry.

    Cover:
    - Market size and growth projections
    - Key competitors and their positioning
    - Emerging trends and disruptors
    - Regulatory or environmental factors
    """,
    expected_output="""
    A market research brief containing:
    - Market overview with size and growth rates
    - Competitive landscape summary (top 3-5 players)
    - 3-5 key trends affecting the industry
    - SWOT summary for {company} in this market
    - Sources and confidence levels
    """
)

strategy_task = Task(
    description="""
    Based on the data analysis and market research, develop
    strategic recommendations for {company}.

    Consider:
    - Short-term actions (next 6 months)
    - Medium-term initiatives (6-18 months)
    - Long-term strategic direction
    - Risk mitigation strategies
    """,
    expected_output="""
    A strategic recommendations document containing:
    - Executive summary (3-4 sentences)
    - 3-5 prioritized recommendations, each with:
      - Clear action statement
      - Rationale based on analysis/research
      - Expected impact
      - Key risks and mitigations
      - Implementation considerations
    - Recommended next steps
    """
)

# --- Hierarchical Crew ---

crew = Crew(
    agents=[data_analyst, market_researcher, strategy_consultant],
    tasks=[data_analysis_task, market_research_task, strategy_task],
    process=Process.hierarchical,  # Manager coordinates
    manager_llm=manager_llm,  # LLM for the manager
    verbose=True
)

# --- Alternative: Custom Manager Agent ---
# Uncomment to use a custom manager instead of manager_llm

# custom_manager = Agent(
#     role="Project Director",
#     goal="Coordinate the team to deliver comprehensive strategic analysis",
#     backstory="""You are an experienced project director who excels at
#     coordinating cross-functional teams. You understand each team member's
#     strengths and delegate tasks accordingly. You ensure quality and
#     coherence in the final deliverable.""",
#     llm=manager_llm,
#     allow_delegation=True
# )
#
# crew_with_custom_manager = Crew(
#     agents=[data_analyst, market_researcher, strategy_consultant],
#     tasks=[data_analysis_task, market_research_task, strategy_task],
#     process=Process.hierarchical,
#     manager_agent=custom_manager,  # Custom manager instead of manager_llm
#     verbose=True
# )

# --- Execution ---

if __name__ == "__main__":
    # Run hierarchical crew
    result = crew.kickoff(inputs={"company": "TechStartup Inc."})

    print("\n" + "="*60)
    print("STRATEGIC ANALYSIS COMPLETE")
    print("="*60)
    print(result.raw)

    # Show how Manager delegated tasks
    print("\n" + "="*60)
    print("TASK DELEGATION SUMMARY:")
    print("="*60)
    for task_output in result.tasks_output:
        print(f"- {task_output.description[:50]}... → {task_output.agent}")
