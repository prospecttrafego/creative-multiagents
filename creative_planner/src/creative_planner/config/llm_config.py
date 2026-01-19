"""
Configuracao de LLMs por tipo de agente.

Implementa estrategia hibrida:
- Manager: GPT-4o (forte raciocinio)
- Criativos: Claude 3.5 Sonnet (criatividade)
- Analiticos: GPT-4o-mini (custo-beneficio)
- Estrategicos: GPT-4o (balanceado)
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional
from crewai import LLM

from creative_planner.config.settings import settings


class AgentRole(str, Enum):
    """Tipos de agentes no sistema."""

    # Manager
    CREATIVE_DIRECTOR = "creative_director"

    # Especialistas Criativos
    COPYWRITER = "copywriter"
    VISUAL_STORYTELLER = "visual_storyteller"

    # Especialistas Analiticos
    DATA_ANALYST = "data_analyst"
    COMPETITIVE_ANALYST = "competitive_analyst"
    QA_GUARDIAN = "qa_guardian"

    # Especialistas Estrategicos
    CREATIVE_STRATEGIST = "creative_strategist"
    TREND_HUNTER = "trend_hunter"


@dataclass
class LLMConfig:
    """Configuracao de LLM para um agente."""

    model: str
    temperature: float
    max_tokens: Optional[int] = None

    def to_llm(self) -> LLM:
        """Converte para objeto LLM do CrewAI."""
        return LLM(
            model=self.model,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )


# Mapeamento de roles para configuracoes de LLM
LLM_CONFIGS: dict[AgentRole, LLMConfig] = {
    # Manager: GPT-4o com baixa temperatura para decisoes precisas
    AgentRole.CREATIVE_DIRECTOR: LLMConfig(
        model=settings.MANAGER_LLM_MODEL,
        temperature=settings.MANAGER_TEMPERATURE,
    ),
    # Criativos: Claude para melhor criatividade e nuance
    AgentRole.COPYWRITER: LLMConfig(
        model=settings.WORKER_CREATIVE_LLM_MODEL,
        temperature=settings.CREATIVE_TEMPERATURE,
    ),
    AgentRole.VISUAL_STORYTELLER: LLMConfig(
        model=settings.WORKER_CREATIVE_LLM_MODEL,
        temperature=settings.CREATIVE_TEMPERATURE,
    ),
    # Analiticos: GPT-4o-mini para custo-beneficio
    AgentRole.DATA_ANALYST: LLMConfig(
        model=settings.WORKER_ANALYTICAL_LLM_MODEL,
        temperature=settings.ANALYTICAL_TEMPERATURE,
    ),
    AgentRole.COMPETITIVE_ANALYST: LLMConfig(
        model=settings.WORKER_ANALYTICAL_LLM_MODEL,
        temperature=settings.ANALYTICAL_TEMPERATURE,
    ),
    AgentRole.QA_GUARDIAN: LLMConfig(
        model=settings.WORKER_ANALYTICAL_LLM_MODEL,
        temperature=settings.ANALYTICAL_TEMPERATURE,
    ),
    # Estrategicos: GPT-4o para balanco entre criatividade e precisao
    AgentRole.CREATIVE_STRATEGIST: LLMConfig(
        model=settings.WORKER_STRATEGIC_LLM_MODEL,
        temperature=settings.STRATEGIC_TEMPERATURE,
    ),
    AgentRole.TREND_HUNTER: LLMConfig(
        model=settings.WORKER_STRATEGIC_LLM_MODEL,
        temperature=settings.STRATEGIC_TEMPERATURE,
    ),
}


def get_llm_for_role(role: AgentRole) -> LLM:
    """
    Retorna o LLM configurado para um determinado role de agente.

    Args:
        role: O role do agente

    Returns:
        Objeto LLM configurado para o role
    """
    config = LLM_CONFIGS.get(role)
    if config is None:
        # Fallback para configuracao padrao
        config = LLMConfig(
            model=settings.WORKER_ANALYTICAL_LLM_MODEL,
            temperature=settings.ANALYTICAL_TEMPERATURE,
        )
    return config.to_llm()


def get_manager_llm() -> LLM:
    """Retorna o LLM para o Manager Agent (Creative Director)."""
    return get_llm_for_role(AgentRole.CREATIVE_DIRECTOR)


def get_creative_llm() -> LLM:
    """Retorna o LLM para agentes criativos."""
    return get_llm_for_role(AgentRole.COPYWRITER)


def get_analytical_llm() -> LLM:
    """Retorna o LLM para agentes analiticos."""
    return get_llm_for_role(AgentRole.DATA_ANALYST)


def get_strategic_llm() -> LLM:
    """Retorna o LLM para agentes estrategicos."""
    return get_llm_for_role(AgentRole.CREATIVE_STRATEGIST)
