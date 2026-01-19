"""
QA Crew - Fase 7 do Pipeline.

Revisao de qualidade e compliance com o QA Guardian:
- Revisao de claims
- Compliance de plataforma
- Riscos de marca
"""

from crewai import Agent, Crew, Task, Process

from creative_planner.crews.base import crew_config
from creative_planner.config.llm_config import get_llm_for_role
from creative_planner.knowledge import get_all_knowledge_sources


class QACrew:
    """
    Crew de QA & Compliance - Fase 7.

    Executa revisao completa de:
    1. Claims e promessas
    2. Compliance com plataformas
    3. Riscos de marca
    4. Flags de conteudo IA
    """

    def __init__(self):
        self.agents_config = crew_config.agents_config
        self.tasks_config = crew_config.tasks_config

    def _create_qa_guardian(self) -> Agent:
        """Cria o agente QA Guardian."""
        config = self.agents_config["qa_guardian"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("qa_guardian"),
            verbose=True,
        )

    def _create_qa_review_task(self, agent: Agent, inputs: dict) -> Task:
        """Cria a task de revisao de QA."""
        config = self.tasks_config["qa_review_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
        )

    def create_crew(self, inputs: dict) -> Crew:
        """Cria a crew de QA."""
        qa_guardian = self._create_qa_guardian()
        qa_task = self._create_qa_review_task(qa_guardian, inputs)

        return Crew(
            agents=[qa_guardian],
            tasks=[qa_task],
            process=Process.sequential,
            knowledge_sources=get_all_knowledge_sources(),
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """Executa a crew de QA."""
        crew = self.create_crew(inputs)
        result = crew.kickoff()

        return {
            "qa_report": result.raw,
        }
