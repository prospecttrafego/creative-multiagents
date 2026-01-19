"""
Scriptwriting Crew - Fase 4 do Pipeline.

Cria roteiros com o Copywriter:
- Roteiro base
- Variacoes de gancho
- Variacoes de CTA
"""

from crewai import Agent, Crew, Task, Process

from creative_planner.crews.base import crew_config
from creative_planner.config.llm_config import get_llm_for_role
from creative_planner.knowledge import get_all_knowledge_sources


class ScriptwritingCrew:
    """
    Crew de Criacao de Roteiros - Fase 4.

    Para cada Creative Spec, cria:
    1. Roteiro base (gancho + corpo + CTA)
    2. Variacoes de gancho
    3. Variacoes de CTA
    """

    def __init__(self):
        self.agents_config = crew_config.agents_config
        self.tasks_config = crew_config.tasks_config

    def _create_copywriter(self) -> Agent:
        """Cria o agente Copywriter."""
        config = self.agents_config["copywriter"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("copywriter"),
            verbose=True,
        )

    def _create_script_task(self, agent: Agent, inputs: dict) -> Task:
        """Cria a task de criacao de roteiro."""
        config = self.tasks_config["script_creation_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
        )

    def _create_hook_variations_task(
        self, agent: Agent, inputs: dict, context: list[Task]
    ) -> Task:
        """Cria a task de variacoes de gancho."""
        config = self.tasks_config["hook_variations_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
            context=context,
        )

    def _create_cta_variations_task(
        self, agent: Agent, inputs: dict, context: list[Task]
    ) -> Task:
        """Cria a task de variacoes de CTA."""
        config = self.tasks_config["cta_variations_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
            context=context,
        )

    def create_crew_for_script(self, inputs: dict) -> Crew:
        """
        Cria crew para um roteiro especifico.

        Args:
            inputs: Variaveis incluindo creative spec do roteiro

        Returns:
            Crew configurada
        """
        copywriter = self._create_copywriter()

        script_task = self._create_script_task(copywriter, inputs)
        hook_task = self._create_hook_variations_task(
            copywriter, inputs, context=[script_task]
        )
        cta_task = self._create_cta_variations_task(
            copywriter, inputs, context=[script_task]
        )

        return Crew(
            agents=[copywriter],
            tasks=[script_task, hook_task, cta_task],
            process=Process.sequential,
            knowledge_sources=get_all_knowledge_sources(),
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """Executa a crew para um roteiro."""
        crew = self.create_crew_for_script(inputs)
        result = crew.kickoff()

        return {
            "script": result.tasks_output[0].raw if len(result.tasks_output) > 0 else "",
            "hook_variations": result.tasks_output[1].raw if len(result.tasks_output) > 1 else "",
            "cta_variations": result.tasks_output[2].raw if len(result.tasks_output) > 2 else "",
            "raw": result.raw,
        }

    def kickoff_all_scripts(self, scripts_inputs: list[dict]) -> list[dict]:
        """
        Executa a crew para multiplos roteiros.

        Args:
            scripts_inputs: Lista de inputs, um por script

        Returns:
            Lista de resultados
        """
        results = []
        for inputs in scripts_inputs:
            result = self.kickoff(inputs)
            results.append(result)
        return results
