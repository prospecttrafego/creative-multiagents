"""
Flow with Crew Integration Example
==================================

This example demonstrates how to orchestrate multiple Crews using Flows.
Flows provide precise control over execution order, conditional routing,
and state management.

Key Concepts:
- @start() marks the entry point
- @listen() chains methods together
- @router() enables conditional branching
- State persists across the flow

Run: python flow-with-crew.py
"""

from crewai import Agent, Task, Crew, Process, LLM
from crewai.flow.flow import Flow, start, listen, router, and_, or_
from pydantic import BaseModel
from typing import Optional

# --- State Definition ---
# Structured state with Pydantic for type safety

class PipelineState(BaseModel):
    topic: str = ""
    research_output: str = ""
    analysis_output: str = ""
    quality_score: float = 0.0
    final_output: str = ""
    status: str = "pending"
    error: Optional[str] = None

# --- Reusable Agent/Task Factories ---

def create_research_crew(topic: str) -> Crew:
    """Factory for research crew."""
    researcher = Agent(
        role="Research Specialist",
        goal=f"Conduct thorough research on {topic}",
        backstory="Expert researcher with access to diverse sources",
        verbose=True
    )

    task = Task(
        description=f"""
        Research {topic} comprehensively.
        Include key facts, recent developments, and expert opinions.
        Cite sources where possible.
        """,
        expected_output="Detailed research findings in markdown with citations",
        agent=researcher
    )

    return Crew(
        agents=[researcher],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )

def create_analysis_crew(research: str) -> Crew:
    """Factory for analysis crew."""
    analyst = Agent(
        role="Senior Analyst",
        goal="Provide insightful analysis of research findings",
        backstory="Strategic analyst skilled at finding patterns and implications",
        verbose=True
    )

    task = Task(
        description=f"""
        Analyze the following research findings:

        {research}

        Identify:
        - Key themes and patterns
        - Strategic implications
        - Gaps or areas needing more research
        - Actionable recommendations
        """,
        expected_output="""
        Analysis report containing:
        - Executive summary
        - Key themes identified
        - Strategic implications
        - Recommendations
        - Confidence score (0-100)
        """,
        agent=analyst
    )

    return Crew(
        agents=[analyst],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )

def create_quality_crew(content: str) -> Crew:
    """Factory for quality review crew."""
    reviewer = Agent(
        role="Quality Reviewer",
        goal="Ensure content meets quality standards",
        backstory="Meticulous editor focused on accuracy and clarity",
        verbose=True
    )

    task = Task(
        description=f"""
        Review the following content for quality:

        {content}

        Check for:
        - Factual accuracy
        - Logical consistency
        - Clarity of expression
        - Completeness

        Provide a quality score from 0-100.
        """,
        expected_output="""
        Quality review report:
        - Quality Score: [0-100]
        - Strengths: [bullet points]
        - Areas for improvement: [bullet points]
        - Overall assessment: [PASS/NEEDS_REVISION/FAIL]
        """,
        agent=reviewer
    )

    return Crew(
        agents=[reviewer],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )

# --- Flow Definition ---

class ResearchPipeline(Flow[PipelineState]):
    """
    Multi-stage research pipeline with quality routing.

    Flow:
    1. Research phase → Conducts initial research
    2. Analysis phase → Analyzes research findings
    3. Quality check → Reviews output quality
    4. Route based on quality score:
       - High quality (>80) → Publish
       - Medium quality (50-80) → Revise
       - Low quality (<50) → Restart research
    """

    @start()
    def initialize(self):
        """Entry point: Initialize the pipeline."""
        print(f"🚀 Starting research pipeline for: {self.state.topic}")
        self.state.status = "researching"
        return self.state.topic

    @listen(initialize)
    def research_phase(self, topic):
        """Execute research crew."""
        print("📚 Research phase...")

        research_crew = create_research_crew(topic)
        result = research_crew.kickoff()

        self.state.research_output = result.raw
        self.state.status = "analyzing"

        return result.raw

    @listen(research_phase)
    def analysis_phase(self, research):
        """Execute analysis crew."""
        print("🔍 Analysis phase...")

        analysis_crew = create_analysis_crew(research)
        result = analysis_crew.kickoff()

        self.state.analysis_output = result.raw
        self.state.status = "reviewing"

        return result.raw

    @listen(analysis_phase)
    def quality_check(self, analysis):
        """Execute quality review crew."""
        print("✅ Quality check phase...")

        quality_crew = create_quality_crew(analysis)
        result = quality_crew.kickoff()

        # Extract quality score from output
        # In production, use output_json for structured extraction
        self.state.quality_score = self._extract_score(result.raw)

        return result.raw

    @router(quality_check)
    def route_by_quality(self):
        """Route based on quality score."""
        score = self.state.quality_score
        print(f"📊 Quality score: {score}")

        if score >= 80:
            return "high_quality"
        elif score >= 50:
            return "medium_quality"
        else:
            return "low_quality"

    @listen("high_quality")
    def publish(self):
        """High quality: Ready to publish."""
        print("🎉 High quality achieved! Publishing...")
        self.state.final_output = self.state.analysis_output
        self.state.status = "published"
        return "Published successfully!"

    @listen("medium_quality")
    def revise(self):
        """Medium quality: Needs revision."""
        print("📝 Medium quality. Initiating revision...")
        self.state.status = "revising"
        # In a real flow, this could loop back to analysis
        # For demo, we accept with note
        self.state.final_output = f"[REVISED] {self.state.analysis_output}"
        return "Revised and published"

    @listen("low_quality")
    def restart(self):
        """Low quality: Need to restart."""
        print("⚠️ Low quality. Needs significant rework.")
        self.state.status = "needs_rework"
        self.state.error = "Quality below threshold"
        return "Flagged for rework"

    def _extract_score(self, output: str) -> float:
        """Extract quality score from review output."""
        # Simple extraction - in production use structured output
        import re
        match = re.search(r'Quality Score:\s*(\d+)', output)
        if match:
            return float(match.group(1))
        return 75.0  # Default if not found

# --- Execution ---

if __name__ == "__main__":
    # Create and run the flow
    flow = ResearchPipeline()

    # Set initial state
    result = flow.kickoff(inputs={"topic": "AI Agent Frameworks"})

    print("\n" + "="*60)
    print("PIPELINE COMPLETE")
    print("="*60)
    print(f"Status: {flow.state.status}")
    print(f"Quality Score: {flow.state.quality_score}")
    print(f"\nFinal Output Preview:")
    print(flow.state.final_output[:500] if flow.state.final_output else "N/A")

    # Visualize the flow (generates PNG)
    # flow.plot("research_pipeline")
