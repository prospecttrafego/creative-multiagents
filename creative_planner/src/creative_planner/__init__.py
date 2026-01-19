"""
Creative Planner - Sistema Multi-Agente CrewAI para Planejamento de Criativos

Este sistema orquestra uma equipe de agentes especializados para transformar
objetivos de campanha em pacotes criativos prontos para producao.

Arquitetura:
- 1 Manager (Creative Director)
- 7 Especialistas (Trend Hunter, Competitive Analyst, Data Analyst,
  Creative Strategist, Copywriter, Visual Storyteller, QA Guardian)
- 8 Fases de Workflow
- 4 Debates Estruturados
- 3 Checkpoints Humanos

Uso:
    from creative_planner import CreativePipelineFlow
    from creative_planner.models import CampaignBrief

    brief = CampaignBrief(...)
    flow = CreativePipelineFlow(brief=brief)
    result = flow.kickoff()
"""

__version__ = "0.1.0"
__author__ = "ALMA"

# Config
from creative_planner.config.settings import settings

# Models
from creative_planner.models.inputs import CampaignBrief, ProjectScope
from creative_planner.models.state import PipelineState

# Flow
from creative_planner.flows import CreativePipelineFlow

# Guardrails
from creative_planner.guardrails import validate_brief

__all__ = [
    # Config
    "settings",
    # Models
    "CampaignBrief",
    "ProjectScope",
    "PipelineState",
    # Flow
    "CreativePipelineFlow",
    # Guardrails
    "validate_brief",
    # Meta
    "__version__",
]
