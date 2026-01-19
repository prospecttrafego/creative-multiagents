"""
Research Crew - Fase 2 do Pipeline.

Executa pesquisa paralela com 3 agentes especialistas:
- Trend Hunter: Tendencias de plataformas
- Competitive Analyst: Inteligencia competitiva
- Data Analyst: Performance historica
"""

from crewai import Agent, Crew, Task, Process

from creative_planner.crews.base import crew_config, create_agent_with_llm
from creative_planner.config.llm_config import get_llm_for_role
from creative_planner.knowledge import get_all_knowledge_sources
from creative_planner.tools import (
    TrendResearchTool,
    CompetitiveIntelTool,
    PerformanceDataTool,
)


class ResearchCrew:
    """
    Crew de Pesquisa - Fase 2.

    Executa 3 tasks de pesquisa em paralelo:
    1. Pesquisa de tendencias
    2. Analise competitiva
    3. Analise de performance historica
    """

    def __init__(self):
        self.agents_config = crew_config.agents_config
        self.tasks_config = crew_config.tasks_config

    def _create_trend_hunter(self) -> Agent:
        """Cria o agente Trend Hunter."""
        config = self.agents_config["trend_hunter"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("trend_hunter"),
            tools=[TrendResearchTool()],
            verbose=True,
        )

    def _create_competitive_analyst(self) -> Agent:
        """Cria o agente Competitive Analyst."""
        config = self.agents_config["competitive_analyst"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("competitive_analyst"),
            tools=[CompetitiveIntelTool()],
            verbose=True,
        )

    def _create_data_analyst(self) -> Agent:
        """Cria o agente Data Analyst."""
        config = self.agents_config["data_analyst"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("data_analyst"),
            tools=[PerformanceDataTool()],
            verbose=True,
        )

    def _create_trend_task(self, agent: Agent, inputs: dict) -> Task:
        """Cria a task de pesquisa de tendencias."""
        config = self.tasks_config["trend_research_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
        )

    def _create_competitive_task(self, agent: Agent, inputs: dict) -> Task:
        """Cria a task de analise competitiva."""
        config = self.tasks_config["competitive_research_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
        )

    def _create_performance_task(self, agent: Agent, inputs: dict) -> Task:
        """Cria a task de analise de performance."""
        config = self.tasks_config["performance_analysis_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
        )

    def create_crew(self, inputs: dict) -> Crew:
        """
        Cria a crew de pesquisa.

        Args:
            inputs: Dicionario com variaveis para as tasks
                   (product_name, target_audience, etc.)

        Returns:
            Crew configurada e pronta para execucao
        """
        # Criar agentes
        trend_hunter = self._create_trend_hunter()
        competitive_analyst = self._create_competitive_analyst()
        data_analyst = self._create_data_analyst()

        # Criar tasks
        trend_task = self._create_trend_task(trend_hunter, inputs)
        competitive_task = self._create_competitive_task(competitive_analyst, inputs)
        performance_task = self._create_performance_task(data_analyst, inputs)

        # Criar crew com processo sequencial
        # (poderia ser paralelo com async_execution=True nas tasks)
        return Crew(
            agents=[trend_hunter, competitive_analyst, data_analyst],
            tasks=[trend_task, competitive_task, performance_task],
            process=Process.sequential,
            knowledge_sources=get_all_knowledge_sources(),
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """
        Executa a crew de pesquisa.

        Args:
            inputs: Variaveis para as tasks

        Returns:
            Dicionario com os resultados de cada pesquisa
        """
        crew = self.create_crew(inputs)
        result = crew.kickoff()

        # Extrai resultados individuais
        return {
            "trend_report": result.tasks_output[0].raw if len(result.tasks_output) > 0 else "",
            "competitive_report": result.tasks_output[1].raw if len(result.tasks_output) > 1 else "",
            "performance_report": result.tasks_output[2].raw if len(result.tasks_output) > 2 else "",
            "raw": result.raw,
        }
