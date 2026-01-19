"""
Estado Global do Pipeline (PipelineState).

Mantém todo o estado do pipeline de planejamento criativo.
Usa Pydantic para type safety e validacao.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

from creative_planner.models.inputs import CampaignBrief, ProjectScope
from creative_planner.models.outputs import (
    CreativeSpec,
    Script,
    HookVariation,
    CTAVariation,
    Storyboard,
    TestingMatrix,
    QAReport,
    ComplianceFlag,
    ScriptPack,
    StoryboardPack,
    TestingPlan,
    ExecutiveSummary,
)
from creative_planner.models.debate import DebateResult, DissentingOpinion


class PhaseStatus(str, Enum):
    """Status de cada fase do pipeline."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REQUIRES_REVISION = "requires_revision"
    APPROVED = "approved"
    FAILED = "failed"


class PipelineState(BaseModel):
    """
    Estado global do pipeline de planejamento criativo.

    Este estado e mantido pelo Flow e passa por todas as fases.
    Usa @persist() para salvar em checkpoints criticos.
    """

    # =========================================================================
    # Metadata
    # =========================================================================
    campaign_id: str = Field(default="", description="ID unico da campanha")
    created_at: datetime = Field(
        default_factory=datetime.now, description="Data de criacao"
    )
    updated_at: datetime = Field(
        default_factory=datetime.now, description="Ultima atualizacao"
    )
    current_phase: str = Field(default="intake", description="Fase atual")
    status: PhaseStatus = Field(
        default=PhaseStatus.PENDING, description="Status atual"
    )

    # =========================================================================
    # Fase 1: Intake & Contextualizacao
    # =========================================================================
    brief: Optional[CampaignBrief] = Field(
        default=None, description="Brief da campanha"
    )
    scope: Optional[ProjectScope] = Field(
        default=None, description="Escopo definido"
    )
    intake_notes: str = Field(default="", description="Notas do intake")

    # =========================================================================
    # Fase 2: Research Sprint
    # =========================================================================
    trend_report: Optional[str] = Field(
        default=None, description="Relatorio de tendencias (Trend Hunter)"
    )
    competitive_report: Optional[str] = Field(
        default=None, description="Relatorio competitivo (Competitive Analyst)"
    )
    performance_report: Optional[str] = Field(
        default=None, description="Relatorio de performance (Data Analyst)"
    )

    # =========================================================================
    # Debate 1: Diagnostico Inicial
    # =========================================================================
    diagnostic_synthesis: Optional[str] = Field(
        default=None, description="Sintese do diagnostico"
    )
    initial_hypotheses: List[str] = Field(
        default_factory=list, description="Hipoteses iniciais geradas"
    )

    # =========================================================================
    # Fase 3: Definicao Estrategica
    # =========================================================================
    strategic_directions: List[Dict[str, Any]] = Field(
        default_factory=list, description="Direcoes estrategicas propostas"
    )
    chosen_direction: Optional[Dict[str, Any]] = Field(
        default=None, description="Direcao escolhida"
    )
    creative_specs: List[CreativeSpec] = Field(
        default_factory=list, description="Specs criativos definidos"
    )
    frameworks_selected: List[str] = Field(
        default_factory=list, description="Frameworks selecionados"
    )

    # =========================================================================
    # Debate 2: Direcao Estrategica
    # =========================================================================
    strategy_debate_result: Optional[str] = Field(
        default=None, description="Resultado do debate de estrategia"
    )

    # =========================================================================
    # Checkpoint 1: Pos-Direcao Estrategica
    # =========================================================================
    checkpoint1_approved: bool = Field(
        default=False, description="Aprovacao do checkpoint 1"
    )
    checkpoint1_feedback: str = Field(
        default="", description="Feedback do checkpoint 1"
    )
    checkpoint1_timestamp: Optional[datetime] = Field(
        default=None, description="Timestamp do checkpoint 1"
    )

    # =========================================================================
    # Fase 4: Criacao de Roteiros
    # =========================================================================
    scripts: List[Script] = Field(
        default_factory=list, description="Roteiros criados"
    )
    hook_variations: Dict[str, List[HookVariation]] = Field(
        default_factory=dict, description="Variacoes de hook por script"
    )
    cta_variations: Dict[str, List[CTAVariation]] = Field(
        default_factory=dict, description="Variacoes de CTA por script"
    )

    # =========================================================================
    # Checkpoint 2: Pos-Roteiros (Opcional)
    # =========================================================================
    checkpoint2_approved: bool = Field(
        default=False, description="Aprovacao do checkpoint 2"
    )
    checkpoint2_feedback: str = Field(
        default="", description="Feedback do checkpoint 2"
    )
    checkpoint2_skipped: bool = Field(
        default=False, description="Se checkpoint 2 foi pulado"
    )

    # =========================================================================
    # Fase 5: Storyboarding
    # =========================================================================
    storyboards: List[Storyboard] = Field(
        default_factory=list, description="Storyboards criados"
    )

    # =========================================================================
    # Fase 6: Matriz de Testes
    # =========================================================================
    testing_matrix: Optional[TestingMatrix] = Field(
        default=None, description="Matriz de testes"
    )

    # =========================================================================
    # Debate 3: Variacoes e Testes
    # =========================================================================
    variations_debate_result: Optional[str] = Field(
        default=None, description="Resultado do debate de variacoes"
    )

    # =========================================================================
    # Fase 7: QA & Compliance
    # =========================================================================
    qa_report: Optional[QAReport] = Field(
        default=None, description="Relatorio de QA"
    )
    compliance_flags: List[ComplianceFlag] = Field(
        default_factory=list, description="Flags de compliance"
    )

    # =========================================================================
    # Debate 4: Revisao Final
    # =========================================================================
    final_review_result: Optional[str] = Field(
        default=None, description="Resultado da revisao final"
    )

    # =========================================================================
    # Checkpoint 3: Revisao Final (OBRIGATORIO)
    # =========================================================================
    checkpoint3_approved: bool = Field(
        default=False, description="Aprovacao do checkpoint 3 (obrigatorio)"
    )
    checkpoint3_feedback: str = Field(
        default="", description="Feedback do checkpoint 3"
    )
    checkpoint3_timestamp: Optional[datetime] = Field(
        default=None, description="Timestamp do checkpoint 3"
    )
    production_ready: bool = Field(
        default=False, description="Se esta pronto para producao"
    )

    # =========================================================================
    # Fase 8: Empacotamento Final
    # =========================================================================
    script_pack: Optional[ScriptPack] = Field(
        default=None, description="Pack de scripts"
    )
    storyboard_pack: Optional[StoryboardPack] = Field(
        default=None, description="Pack de storyboards"
    )
    testing_plan: Optional[TestingPlan] = Field(
        default=None, description="Plano de testes"
    )
    executive_summary: Optional[ExecutiveSummary] = Field(
        default=None, description="Sumario executivo"
    )

    # =========================================================================
    # Historico de Debates
    # =========================================================================
    debate_history: List[DebateResult] = Field(
        default_factory=list, description="Historico de todos os debates"
    )
    dissenting_opinions: List[DissentingOpinion] = Field(
        default_factory=list, description="Opinioes divergentes registradas"
    )

    # =========================================================================
    # Erros e Logs
    # =========================================================================
    errors: List[Dict[str, Any]] = Field(
        default_factory=list, description="Erros ocorridos"
    )
    logs: List[str] = Field(
        default_factory=list, description="Logs de execucao"
    )

    def update_phase(self, phase: str, status: PhaseStatus) -> None:
        """Atualiza a fase e status atual."""
        self.current_phase = phase
        self.status = status
        self.updated_at = datetime.now()

    def add_log(self, message: str) -> None:
        """Adiciona mensagem ao log."""
        timestamp = datetime.now().isoformat()
        self.logs.append(f"[{timestamp}] {message}")

    def add_error(self, phase: str, error: str, details: Optional[Dict] = None) -> None:
        """Registra um erro."""
        self.errors.append({
            "phase": phase,
            "error": error,
            "details": details or {},
            "timestamp": datetime.now().isoformat(),
        })

    class Config:
        use_enum_values = True
