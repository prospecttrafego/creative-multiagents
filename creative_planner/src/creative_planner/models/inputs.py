"""
Modelos de Input para o Creative Planner.

Define os tipos de dados que o usuario fornece para iniciar o pipeline.
"""

from enum import Enum
from typing import Optional, List, Dict
from pydantic import BaseModel, Field


class CampaignObjective(str, Enum):
    """Objetivo da campanha."""

    AWARENESS = "awareness"
    CONSIDERATION = "consideration"
    CONVERSION = "conversion"
    RETENTION = "retention"


class Platform(str, Enum):
    """Plataformas de destino."""

    INSTAGRAM_REELS = "instagram_reels"
    TIKTOK = "tiktok"
    YOUTUBE_SHORTS = "youtube_shorts"
    FACEBOOK = "facebook"
    YOUTUBE = "youtube"
    LINKEDIN = "linkedin"
    TWITTER = "twitter"


class ProductionBudget(str, Enum):
    """Nivel de budget de producao."""

    LOW = "low"  # UGC apenas
    MEDIUM = "medium"  # UGC + algumas cenas produzidas
    HIGH = "high"  # Producao completa


class ToneOfVoice(str, Enum):
    """Tom de voz da campanha."""

    ASPIRATIONAL = "aspirational"
    RELATABLE = "relatable"
    AUTHORITATIVE = "authoritative"
    PLAYFUL = "playful"
    URGENT = "urgent"
    EDUCATIONAL = "educational"


class CampaignBrief(BaseModel):
    """
    Brief de campanha fornecido pelo usuario.

    Este e o input principal que inicia todo o pipeline.
    """

    # Campos obrigatorios
    objective: CampaignObjective = Field(
        ..., description="Objetivo principal da campanha"
    )
    product_name: str = Field(..., description="Nome do produto/servico")
    product_description: str = Field(
        ..., description="Descricao detalhada do produto/servico"
    )
    target_audience: str = Field(
        ..., description="Descricao do publico-alvo (demografico, psicografico)"
    )
    platforms: List[Platform] = Field(
        ..., min_length=1, description="Plataformas de destino"
    )
    production_budget: ProductionBudget = Field(
        ..., description="Nivel de budget para producao"
    )
    timeline_days: int = Field(
        ..., ge=1, le=90, description="Prazo em dias para producao"
    )

    # Contexto da marca (opcional mas recomendado)
    brand_name: Optional[str] = Field(
        default=None, description="Nome da marca (se diferente do produto)"
    )
    brand_voice: Optional[ToneOfVoice] = Field(
        default=None, description="Tom de voz da marca"
    )
    brand_values: Optional[List[str]] = Field(
        default=None, description="Valores da marca"
    )

    # Guidelines (opcional)
    approved_claims: Optional[List[str]] = Field(
        default=None, description="Claims aprovados que podem ser usados"
    )
    words_to_use: Optional[List[str]] = Field(
        default=None, description="Palavras/frases preferidas"
    )
    words_to_avoid: Optional[List[str]] = Field(
        default=None, description="Palavras/frases a evitar"
    )
    visual_guidelines: Optional[str] = Field(
        default=None, description="Guidelines visuais (cores, estilo, etc)"
    )

    # Historico (opcional mas muito util)
    previous_winners: Optional[str] = Field(
        default=None, description="Criativos anteriores que performaram bem"
    )
    previous_losers: Optional[str] = Field(
        default=None, description="Criativos anteriores que nao funcionaram"
    )
    competitor_references: Optional[List[str]] = Field(
        default=None, description="Referencias de concorrentes a analisar"
    )

    # Escopo
    num_scripts_requested: int = Field(
        default=3, ge=1, le=10, description="Quantidade de roteiros desejados"
    )
    max_hook_variations: int = Field(
        default=3, ge=1, le=5, description="Maximo de variacoes de gancho por roteiro"
    )
    max_cta_variations: int = Field(
        default=3, ge=1, le=5, description="Maximo de variacoes de CTA por roteiro"
    )

    # Restricoes especificas
    max_duration_seconds: Optional[int] = Field(
        default=None, ge=5, le=180, description="Duracao maxima do video em segundos"
    )
    must_include: Optional[List[str]] = Field(
        default=None, description="Elementos que devem estar presentes"
    )
    must_exclude: Optional[List[str]] = Field(
        default=None, description="Elementos que nao podem aparecer"
    )

    class Config:
        use_enum_values = True


class ProjectScope(BaseModel):
    """
    Escopo do projeto definido apos intake.

    Gerado pelo Creative Director apos analisar o brief.
    """

    num_scripts: int = Field(..., description="Numero final de scripts a produzir")
    platforms_priority: List[Platform] = Field(
        ..., description="Plataformas em ordem de prioridade"
    )
    primary_platform: Platform = Field(
        ..., description="Plataforma principal para otimizacao"
    )
    variation_depth: str = Field(
        ...,
        pattern="^(light|medium|deep)$",
        description="Profundidade de variacoes: light, medium, deep",
    )
    estimated_tests: int = Field(
        ..., description="Numero estimado de testes na matriz"
    )
    target_duration_seconds: int = Field(
        ..., description="Duracao alvo dos videos em segundos"
    )
    clarifying_questions_answered: Dict[str, str] = Field(
        default_factory=dict,
        description="Perguntas clarificadoras e suas respostas",
    )
    scope_notes: Optional[str] = Field(
        default=None, description="Notas adicionais sobre o escopo"
    )
