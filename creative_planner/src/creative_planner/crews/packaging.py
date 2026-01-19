"""
Packaging Crew - Fase 8 do Pipeline.

Empacotamento final com o Creative Director:
- Script Pack
- Storyboard Pack
- Testing Plan
- Executive Summary
"""

from crewai import Agent, Crew, Task, Process

from creative_planner.crews.base import crew_config
from creative_planner.config.llm_config import get_llm_for_role


class PackagingCrew:
    """
    Crew de Empacotamento - Fase 8.

    Compila todos os outputs em pacotes finais:
    1. Executive Summary
    """

    def __init__(self):
        self.agents_config = crew_config.agents_config
        self.tasks_config = crew_config.tasks_config

    def _create_creative_director(self) -> Agent:
        """Cria o agente Creative Director."""
        config = self.agents_config["creative_director"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("creative_director"),
            verbose=True,
        )

    def _create_executive_summary_task(self, agent: Agent, inputs: dict) -> Task:
        """Cria a task de sumario executivo."""
        config = self.tasks_config["executive_summary_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
        )

    def create_crew(self, inputs: dict) -> Crew:
        """Cria a crew de empacotamento."""
        director = self._create_creative_director()
        summary_task = self._create_executive_summary_task(director, inputs)

        return Crew(
            agents=[director],
            tasks=[summary_task],
            process=Process.sequential,
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """Executa a crew de empacotamento."""
        crew = self.create_crew(inputs)
        result = crew.kickoff()

        return {
            "executive_summary": result.raw,
        }
