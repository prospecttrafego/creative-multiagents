"""
Modelos de Output para o Creative Planner.

Define os tipos de dados gerados pelo pipeline.
"""

from enum import Enum
from typing import Optional, List, Dict
from pydantic import BaseModel, Field


# =============================================================================
# Creative Spec
# =============================================================================


class CreativeSpec(BaseModel):
    """
    Especificacao criativa para cada roteiro.

    Define a estrategia por tras de cada peca criativa.
    """

    script_id: str = Field(..., description="Identificador unico do roteiro")
    target_audience: str = Field(..., description="Publico-alvo especifico")
    core_promise: str = Field(..., description="Promessa central (uma frase)")
    proof_credibility: str = Field(
        ..., description="Elemento que sustenta a promessa"
    )
    friction_to_overcome: str = Field(
        ..., description="Objecao ou barreira do publico a superar"
    )
    dominant_emotion: str = Field(
        ..., description="Emocao dominante que queremos evocar"
    )
    framework: str = Field(
        ..., description="Framework utilizado (PAS, AIDA, BAB, HSO, etc)"
    )
    hypothesis: str = Field(
        ..., description="O que estamos testando com este roteiro"
    )
    primary_kpi: str = Field(..., description="Metrica primaria de sucesso")
    secondary_kpi: Optional[str] = Field(
        default=None, description="Metrica secundaria de sucesso"
    )


# =============================================================================
# Scripts
# =============================================================================


class HookVariation(BaseModel):
    """Variacao de gancho (primeiros 3 segundos)."""

    variation_id: str = Field(..., description="ID da variacao")
    text: str = Field(..., description="Texto do gancho")
    rationale: str = Field(..., description="Por que testar esta variacao")
    hook_type: Optional[str] = Field(
        default=None,
        description="Tipo de gancho (question, statement, shocking, curiosity, etc)",
    )


class CTAVariation(BaseModel):
    """Variacao de Call-to-Action."""

    variation_id: str = Field(..., description="ID da variacao")
    text: str = Field(..., description="Texto do CTA")
    rationale: str = Field(..., description="Por que testar esta variacao")
    cta_type: Optional[str] = Field(
        default=None,
        description="Tipo de CTA (urgency, benefit, curiosity, social_proof, etc)",
    )


class Script(BaseModel):
    """
    Roteiro completo.

    Inclui gancho, corpo, CTA e variacoes.
    """

    script_id: str = Field(..., description="Identificador unico")
    creative_spec: CreativeSpec = Field(..., description="Especificacao criativa")

    # Estrutura base
    hook: str = Field(..., description="Gancho - primeiros 3 segundos")
    body: str = Field(..., description="Corpo - desenvolvimento da mensagem")
    cta: str = Field(..., description="Call-to-Action - chamada para acao")

    # Variacoes
    hook_variations: List[HookVariation] = Field(
        default_factory=list, description="Variacoes de gancho"
    )
    cta_variations: List[CTAVariation] = Field(
        default_factory=list, description="Variacoes de CTA"
    )

    # Metadata
    estimated_duration_seconds: Optional[int] = Field(
        default=None, description="Duracao estimada em segundos"
    )
    word_count: Optional[int] = Field(
        default=None, description="Contagem de palavras"
    )
    direction_notes: str = Field(
        default="", description="Notas de direcao para producao"
    )


# =============================================================================
# Storyboards
# =============================================================================


class Beat(BaseModel):
    """Cada beat do storyboard (momento visual)."""

    timestamp_start: str = Field(..., description="Inicio do beat (ex: '00:00')")
    timestamp_end: str = Field(..., description="Fim do beat (ex: '00:03')")
    section_name: str = Field(
        ..., description="Nome da secao (GANCHO, PROBLEMA, SOLUCAO, CTA, etc)"
    )
    visual_description: str = Field(..., description="Descricao detalhada da cena")
    text_overlay: Optional[str] = Field(
        default=None, description="Texto de overlay/legenda"
    )
    overlay_position: Optional[str] = Field(
        default=None, description="Posicao do overlay (top, center, bottom)"
    )
    audio_description: str = Field(
        ..., description="Descricao do audio (voz, musica, som)"
    )
    production_note: str = Field(
        default="", description="Nota de producao (como executar)"
    )


class Shot(BaseModel):
    """Shot individual para shot list."""

    shot_number: int = Field(..., description="Numero do shot na sequencia")
    shot_type: str = Field(
        ..., description="Tipo de shot (Close-up, Medium, Wide, POV, etc)"
    )
    description: str = Field(..., description="Descricao do shot")
    duration_seconds: Optional[float] = Field(
        default=None, description="Duracao em segundos"
    )
    equipment_suggestion: str = Field(
        default="", description="Equipamento sugerido"
    )
    lighting_note: Optional[str] = Field(
        default=None, description="Nota de iluminacao"
    )


class VisualInitialVariation(BaseModel):
    """Variacao de visual inicial (thumbnail/primeiro frame)."""

    option_id: str = Field(..., description="ID da opcao")
    description: str = Field(..., description="Descricao do primeiro frame")
    thumbnail_concept: Optional[str] = Field(
        default=None, description="Conceito para thumbnail"
    )


class Storyboard(BaseModel):
    """Storyboard completo para um roteiro."""

    script_id: str = Field(..., description="ID do script relacionado")
    total_duration_seconds: int = Field(..., description="Duracao total em segundos")
    primary_platform: str = Field(..., description="Plataforma primaria")
    aspect_ratio: str = Field(
        ..., description="Aspect ratio (9:16, 1:1, 16:9, etc)"
    )

    # Conteudo
    beats: List[Beat] = Field(..., description="Lista de beats")
    shot_list: List[Shot] = Field(..., description="Shot list para producao")
    broll_needed: List[str] = Field(
        default_factory=list, description="Lista de b-roll necessario"
    )
    visual_initial_variations: List[VisualInitialVariation] = Field(
        default_factory=list, description="Variacoes de visual inicial"
    )

    # Validacoes
    safe_zones_check: Dict[str, str] = Field(
        default_factory=dict,
        description="Checagem de safe zones por plataforma (platform -> status)",
    )

    # Metadata
    production_complexity: Optional[str] = Field(
        default=None, description="Nivel de complexidade (low, medium, high)"
    )
    estimated_shoot_time: Optional[str] = Field(
        default=None, description="Tempo estimado de filmagem"
    )


# =============================================================================
# Testing Matrix
# =============================================================================


class TestDimension(BaseModel):
    """Dimensao de teste (variavel a ser testada)."""

    name: str = Field(..., description="Nome da dimensao (ex: 'Hook Type')")
    variants: List[str] = Field(
        ..., min_length=2, description="Variantes a testar (ex: ['A', 'B', 'C'])"
    )


class TestCell(BaseModel):
    """Celula individual da matriz de testes."""

    test_id: str = Field(..., description="ID do teste")
    combination: Dict[str, str] = Field(
        ..., description="Combinacao de dimensoes (ex: {'Hook': 'A', 'CTA': 'B'})"
    )
    base_script_id: str = Field(..., description="ID do roteiro base")
    hypothesis: str = Field(
        ...,
        description="Hipotese: 'Acreditamos que X porque Y. Se certo, veremos Z.'",
    )
    primary_kpi: str = Field(..., description="KPI primario")
    secondary_kpi: Optional[str] = Field(default=None, description="KPI secundario")
    success_criteria: str = Field(..., description="Criterio de sucesso (threshold)")
    min_sample_size: int = Field(..., description="Tamanho minimo de amostra")


class TestingMatrix(BaseModel):
    """Matriz completa de testes criativos."""

    dimensions: List[TestDimension] = Field(..., description="Dimensoes de teste")
    cells: List[TestCell] = Field(..., description="Celulas de teste")
    sequencing_recommendation: List[str] = Field(
        default_factory=list, description="Ordem recomendada de execucao"
    )
    decision_tree: Dict[str, str] = Field(
        default_factory=dict,
        description="Arvore de decisao (ex: 'Se Teste1 vencer -> proximo passo')",
    )


# =============================================================================
# QA & Compliance
# =============================================================================


class ComplianceFlagSeverity(str, Enum):
    """Severidade do flag de compliance."""

    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class ComplianceFlag(BaseModel):
    """Flag de compliance/QA."""

    flag_id: str = Field(..., description="ID do flag")
    severity: ComplianceFlagSeverity = Field(..., description="Severidade")
    category: str = Field(
        ..., description="Categoria (claims, platform, brand, ai_content)"
    )
    description: str = Field(..., description="Descricao do problema")
    location: str = Field(..., description="Localizacao (script_id ou storyboard_id)")
    recommendation: str = Field(..., description="Recomendacao de correcao")
    decision: Optional[str] = Field(
        default=None, description="Decisao tomada sobre o flag"
    )
    mitigated: bool = Field(default=False, description="Se foi mitigado")


class QAReport(BaseModel):
    """Relatorio de QA completo."""

    total_items_reviewed: int = Field(..., description="Total de itens revisados")
    flags: List[ComplianceFlag] = Field(..., description="Lista de flags")
    critical_count: int = Field(..., description="Quantidade de flags criticos")
    warning_count: int = Field(..., description="Quantidade de warnings")
    info_count: int = Field(..., description="Quantidade de infos")
    approved_for_production: bool = Field(
        ..., description="Se esta aprovado para producao"
    )
    requires_human_review: bool = Field(
        ..., description="Se requer revisao humana"
    )
    summary: str = Field(..., description="Resumo do QA")


# =============================================================================
# Final Packs
# =============================================================================


class ScriptPack(BaseModel):
    """Pack final de scripts."""

    scripts: List[Script] = Field(..., description="Lista de scripts")
    total_scripts: int = Field(..., description="Total de scripts")
    total_hook_variations: int = Field(..., description="Total de variacoes de hook")
    total_cta_variations: int = Field(..., description="Total de variacoes de CTA")


class StoryboardPack(BaseModel):
    """Pack final de storyboards."""

    storyboards: List[Storyboard] = Field(..., description="Lista de storyboards")
    total_storyboards: int = Field(..., description="Total de storyboards")
    total_shots: int = Field(..., description="Total de shots")
    production_complexity: str = Field(
        ..., description="Complexidade geral de producao"
    )


class TestingPlan(BaseModel):
    """Plano de testes final."""

    matrix: TestingMatrix = Field(..., description="Matriz de testes")
    total_tests: int = Field(..., description="Total de testes")
    estimated_budget: Optional[float] = Field(
        default=None, description="Budget estimado"
    )
    recommended_timeline: str = Field(
        ..., description="Timeline recomendado para testes"
    )


class ExecutiveSummary(BaseModel):
    """Sumario executivo final."""

    campaign_overview: str = Field(..., description="Visao geral da campanha")
    strategic_decisions: List[str] = Field(
        ..., description="Decisoes estrategicas tomadas"
    )
    risks_and_mitigations: List[str] = Field(
        ..., description="Riscos identificados e mitigacoes"
    )
    recommendations: List[str] = Field(..., description="Recomendacoes")
    dissenting_opinions_summary: List[str] = Field(
        default_factory=list, description="Resumo de opinioes divergentes"
    )
    next_steps: List[str] = Field(..., description="Proximos passos")
