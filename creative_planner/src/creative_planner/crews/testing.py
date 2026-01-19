"""
Testing Matrix Crew - Fase 6 do Pipeline.

Cria matriz de testes com o Creative Strategist:
- Matriz completa de testes
- Hipoteses por teste
- Sequenciamento
"""

from crewai import Agent, Crew, Task, Process

from creative_planner.crews.base import crew_config
from creative_planner.config.llm_config import get_llm_for_role
from creative_planner.knowledge import get_all_knowledge_sources


class TestingMatrixCrew:
    """
    Crew de Matriz de Testes - Fase 6.

    Cria a matriz de testes criativos com:
    1. Dimensoes de teste
    2. Celulas de teste com hipoteses
    3. Sequenciamento recomendado
    """

    def __init__(self):
        self.agents_config = crew_config.agents_config
        self.tasks_config = crew_config.tasks_config

    def _create_creative_strategist(self) -> Agent:
        """Cria o agente Creative Strategist."""
        config = self.agents_config["creative_strategist"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("creative_strategist"),
            verbose=True,
        )

    def _create_testing_matrix_task(self, agent: Agent, inputs: dict) -> Task:
        """Cria a task de matriz de testes."""
        config = self.tasks_config["testing_matrix_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
        )

    def create_crew(self, inputs: dict) -> Crew:
        """Cria a crew de matriz de testes."""
        strategist = self._create_creative_strategist()
        testing_task = self._create_testing_matrix_task(strategist, inputs)

        return Crew(
            agents=[strategist],
            tasks=[testing_task],
            process=Process.sequential,
            knowledge_sources=get_all_knowledge_sources(),
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """Executa a crew de matriz de testes."""
        crew = self.create_crew(inputs)
        result = crew.kickoff()

        return {
            "testing_matrix": result.raw,
        }
