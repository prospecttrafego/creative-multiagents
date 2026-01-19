"""
Base e Helpers para Crews.

Fornece funcoes utilitarias e configuracoes compartilhadas entre crews.
"""

from pathlib import Path
from typing import Any
import yaml

from crewai import LLM

from creative_planner.config.llm_config import get_llm_for_role


def get_config_path(filename: str) -> Path:
    """Retorna o caminho para um arquivo de configuracao."""
    return Path(__file__).parent.parent / "config" / filename


def load_yaml_config(filename: str) -> dict[str, Any]:
    """Carrega um arquivo YAML de configuracao."""
    config_path = get_config_path(filename)
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_agents_config() -> dict[str, Any]:
    """Carrega configuracao de agentes."""
    return load_yaml_config("agents.yaml")


def get_tasks_config() -> dict[str, Any]:
    """Carrega configuracao de tasks."""
    return load_yaml_config("tasks.yaml")


def create_agent_with_llm(agent_config: dict, role_key: str, tools: list = None):
    """
    Cria um agente com o LLM apropriado para seu papel.

    Args:
        agent_config: Configuracao do agente do YAML
        role_key: Chave do papel (trend_hunter, copywriter, etc.)
        tools: Lista de tools para o agente

    Returns:
        Agent configurado
    """
    from crewai import Agent

    llm = get_llm_for_role(role_key)

    return Agent(
        role=agent_config.get("role", ""),
        goal=agent_config.get("goal", ""),
        backstory=agent_config.get("backstory", ""),
        llm=llm,
        tools=tools or [],
        verbose=True,
    )


class CrewConfig:
    """Configuracao base para crews."""

    def __init__(self):
        self._agents_config = None
        self._tasks_config = None

    @property
    def agents_config(self) -> dict[str, Any]:
        """Lazy load de configuracao de agentes."""
        if self._agents_config is None:
            self._agents_config = get_agents_config()
        return self._agents_config

    @property
    def tasks_config(self) -> dict[str, Any]:
        """Lazy load de configuracao de tasks."""
        if self._tasks_config is None:
            self._tasks_config = get_tasks_config()
        return self._tasks_config


# Instancia global de configuracao
crew_config = CrewConfig()
