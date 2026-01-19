"""
Strategy Crew - Fase 3 do Pipeline.

Define a estrategia criativa com o Creative Strategist:
- Direcoes estrategicas
- Creative Specs para cada roteiro
"""

from crewai import Agent, Crew, Task, Process

from creative_planner.crews.base import crew_config
from creative_planner.config.llm_config import get_llm_for_role
from creative_planner.knowledge import get_all_knowledge_sources


class StrategyCrew:
    """
    Crew de Estrategia - Fase 3.

    Executa definicao estrategica:
    1. Propoe direcoes estrategicas
    2. Cria Creative Specs para cada roteiro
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

    def _create_strategic_directions_task(self, agent: Agent, inputs: dict) -> Task:
        """Cria a task de direcoes estrategicas."""
        config = self.tasks_config["strategic_directions_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
        )

    def _create_creative_spec_task(
        self, agent: Agent, inputs: dict, context: list[Task]
    ) -> Task:
        """Cria a task de creative specs."""
        config = self.tasks_config["creative_spec_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
            context=context,  # Depende da task anterior
        )

    def create_crew(self, inputs: dict) -> Crew:
        """
        Cria a crew de estrategia.

        Args:
            inputs: Dicionario com variaveis para as tasks

        Returns:
            Crew configurada
        """
        strategist = self._create_creative_strategist()

        directions_task = self._create_strategic_directions_task(strategist, inputs)
        spec_task = self._create_creative_spec_task(
            strategist, inputs, context=[directions_task]
        )

        return Crew(
            agents=[strategist],
            tasks=[directions_task, spec_task],
            process=Process.sequential,
            knowledge_sources=get_all_knowledge_sources(),
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """Executa a crew de estrategia."""
        crew = self.create_crew(inputs)
        result = crew.kickoff()

        return {
            "strategic_directions": result.tasks_output[0].raw if len(result.tasks_output) > 0 else "",
            "creative_specs": result.tasks_output[1].raw if len(result.tasks_output) > 1 else "",
            "raw": result.raw,
        }
