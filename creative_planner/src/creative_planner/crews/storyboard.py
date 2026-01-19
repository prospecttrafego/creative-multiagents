"""
Storyboard Crew - Fase 5 do Pipeline.

Cria storyboards com o Visual Storyteller:
- Storyboard completo (beats, shot list, b-roll)
- Variacoes de visual inicial
"""

from crewai import Agent, Crew, Task, Process

from creative_planner.crews.base import crew_config
from creative_planner.config.llm_config import get_llm_for_role
from creative_planner.knowledge import get_all_knowledge_sources


class StoryboardCrew:
    """
    Crew de Storyboarding - Fase 5.

    Para cada roteiro, cria:
    1. Storyboard completo
    2. Variacoes de visual inicial
    """

    def __init__(self):
        self.agents_config = crew_config.agents_config
        self.tasks_config = crew_config.tasks_config

    def _create_visual_storyteller(self) -> Agent:
        """Cria o agente Visual Storyteller."""
        config = self.agents_config["visual_storyteller"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("visual_storyteller"),
            verbose=True,
        )

    def _create_storyboard_task(self, agent: Agent, inputs: dict) -> Task:
        """Cria a task de storyboard."""
        config = self.tasks_config["storyboard_creation_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
        )

    def _create_visual_variations_task(
        self, agent: Agent, inputs: dict, context: list[Task]
    ) -> Task:
        """Cria a task de variacoes de visual inicial."""
        config = self.tasks_config["visual_initial_variations_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
            context=context,
        )

    def create_crew_for_script(self, inputs: dict) -> Crew:
        """Cria crew para storyboard de um roteiro."""
        visual_storyteller = self._create_visual_storyteller()

        storyboard_task = self._create_storyboard_task(visual_storyteller, inputs)
        visual_task = self._create_visual_variations_task(
            visual_storyteller, inputs, context=[storyboard_task]
        )

        return Crew(
            agents=[visual_storyteller],
            tasks=[storyboard_task, visual_task],
            process=Process.sequential,
            knowledge_sources=get_all_knowledge_sources(),
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """Executa a crew para um storyboard."""
        crew = self.create_crew_for_script(inputs)
        result = crew.kickoff()

        return {
            "storyboard": result.tasks_output[0].raw if len(result.tasks_output) > 0 else "",
            "visual_variations": result.tasks_output[1].raw if len(result.tasks_output) > 1 else "",
            "raw": result.raw,
        }

    def kickoff_all_storyboards(self, scripts_inputs: list[dict]) -> list[dict]:
        """Executa a crew para multiplos storyboards."""
        results = []
        for inputs in scripts_inputs:
            result = self.kickoff(inputs)
            results.append(result)
        return results
