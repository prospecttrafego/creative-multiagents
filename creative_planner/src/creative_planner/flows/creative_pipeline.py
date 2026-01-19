"""
Creative Pipeline Flow - Orquestracao Principal.

Flow de 8 fases + 4 debates + 3 checkpoints para transformar
briefs de campanha em pacotes criativos prontos para producao.
"""

from datetime import datetime
from typing import Optional
from crewai.flow.flow import Flow, listen, router, start
from pydantic import BaseModel

from creative_planner.models.state import PipelineState, PhaseStatus
from creative_planner.models.inputs import CampaignBrief, ProjectScope, Platform
from creative_planner.crews import (
    # Crews de Fase
    ResearchCrew,
    StrategyCrew,
    ScriptwritingCrew,
    StoryboardCrew,
    TestingMatrixCrew,
    QACrew,
    PackagingCrew,
    # Crews de Debate
    DiagnosticDebateCrew,
    StrategyDebateCrew,
    VariationsDebateCrew,
    FinalReviewDebateCrew,
)


class CreativePipelineFlow(Flow[PipelineState]):
    """
    Flow principal do Creative Planner.

    Orquestra 8 fases + 4 debates + 3 checkpoints:

    FASES:
    1. Intake & Contextualizacao
    2. Research Sprint (3 agentes em paralelo)
    3. Definicao Estrategica
    4. Criacao de Roteiros
    5. Storyboarding
    6. Matriz de Testes
    7. QA & Compliance
    8. Empacotamento Final

    DEBATES (Hierarquicos com Creative Director como manager):
    - Debate 1: Diagnostico Inicial (apos Research)
    - Debate 2: Direcao Estrategica (apos Estrategia)
    - Debate 3: Variacoes e Testes (apos Matriz)
    - Debate 4: Revisao Final (apos QA)

    CHECKPOINTS (Human-in-the-Loop):
    - Checkpoint 1: Pos-Direcao Estrategica (Sugerido)
    - Checkpoint 2: Pos-Roteiros (Opcional)
    - Checkpoint 3: Revisao Final (Obrigatorio)
    """

    def __init__(self, brief: Optional[CampaignBrief] = None):
        """Inicializa o flow com o brief opcional."""
        super().__init__()
        self._initial_brief = brief

    # =========================================================================
    # FASE 1: Intake & Contextualizacao
    # =========================================================================

    @start()
    def intake_phase(self) -> str:
        """
        Fase 1: Intake & Contextualizacao.

        Recebe o brief e define o escopo do projeto.
        """
        self.state.add_log("Iniciando Fase 1: Intake")
        self.state.update_phase("intake", PhaseStatus.IN_PROGRESS)

        # Se temos um brief inicial, usar
        if self._initial_brief:
            self.state.brief = self._initial_brief

        # Validar que temos um brief
        if not self.state.brief:
            self.state.add_error(
                "intake", "Brief nao fornecido. Necessario CampaignBrief para continuar."
            )
            self.state.update_phase("intake", PhaseStatus.FAILED)
            return "failed"

        # Criar escopo baseado no brief
        brief = self.state.brief
        scope = ProjectScope(
            num_scripts=brief.num_scripts_requested,
            platforms_priority=brief.platforms,
            primary_platform=brief.platforms[0],
            variation_depth="medium",
            estimated_tests=brief.num_scripts_requested * 3,
            target_duration_seconds=brief.max_duration_seconds or 30,
        )
        self.state.scope = scope

        self.state.add_log(f"Escopo definido: {scope.num_scripts} scripts para {scope.primary_platform}")
        self.state.update_phase("intake", PhaseStatus.COMPLETED)

        return "intake_completed"

    # =========================================================================
    # FASE 2: Research Sprint
    # =========================================================================

    @listen("intake_completed")
    def research_phase(self) -> str:
        """
        Fase 2: Research Sprint.

        3 agentes trabalham em paralelo:
        - Trend Hunter: tendencias e sinais
        - Competitive Analyst: analise competitiva
        - Data Analyst: performance historica
        """
        self.state.add_log("Iniciando Fase 2: Research Sprint")
        self.state.update_phase("research", PhaseStatus.IN_PROGRESS)

        # Preparar inputs para a crew
        inputs = self._prepare_research_inputs()

        try:
            # Executar Research Crew
            crew = ResearchCrew()
            result = crew.kickoff(inputs)

            # Armazenar resultados
            self.state.trend_report = result.get("trend_report", "")
            self.state.competitive_report = result.get("competitive_report", "")
            self.state.performance_report = result.get("performance_report", "")

            self.state.add_log("Research Sprint concluido com sucesso")
            self.state.update_phase("research", PhaseStatus.COMPLETED)

            return "research_completed"

        except Exception as e:
            self.state.add_error("research", str(e))
            self.state.update_phase("research", PhaseStatus.FAILED)
            return "failed"

    # =========================================================================
    # DEBATE 1: Diagnostico Inicial
    # =========================================================================

    @listen("research_completed")
    def diagnostic_debate(self) -> str:
        """
        Debate 1: Diagnostico Inicial.

        Participantes: Trend Hunter, Competitive Analyst, Data Analyst
        Manager: Creative Director

        Questao Central: "Qual e o contexto real em que vamos operar?"
        """
        self.state.add_log("Iniciando Debate 1: Diagnostico")
        self.state.update_phase("debate_diagnostic", PhaseStatus.IN_PROGRESS)

        inputs = {
            "project_context": self._get_project_context(),
            "trend_report": self.state.trend_report or "",
            "competitive_report": self.state.competitive_report or "",
            "performance_report": self.state.performance_report or "",
        }

        try:
            crew = DiagnosticDebateCrew()
            result = crew.kickoff(inputs)

            self.state.diagnostic_synthesis = result.get("diagnostic_synthesis", "")

            self.state.add_log("Debate Diagnostico concluido")
            self.state.update_phase("debate_diagnostic", PhaseStatus.COMPLETED)

            return "diagnostic_completed"

        except Exception as e:
            self.state.add_error("debate_diagnostic", str(e))
            self.state.update_phase("debate_diagnostic", PhaseStatus.FAILED)
            return "failed"

    # =========================================================================
    # FASE 3: Definicao Estrategica
    # =========================================================================

    @listen("diagnostic_completed")
    def strategy_phase(self) -> str:
        """
        Fase 3: Definicao Estrategica.

        Creative Strategist propoe direcoes e cria Creative Specs.
        """
        self.state.add_log("Iniciando Fase 3: Definicao Estrategica")
        self.state.update_phase("strategy", PhaseStatus.IN_PROGRESS)

        inputs = {
            "project_context": self._get_project_context(),
            "diagnostic_synthesis": self.state.diagnostic_synthesis or "",
            "num_scripts": self.state.scope.num_scripts if self.state.scope else 3,
        }

        try:
            crew = StrategyCrew()
            result = crew.kickoff(inputs)

            # Armazenar resultados como strings (serao parseados depois se necessario)
            self.state.strategic_directions = [{"raw": result.get("strategic_directions", "")}]
            self.state.creative_specs = []  # Sera populado com objetos CreativeSpec

            self.state.add_log("Estrategia definida com sucesso")
            self.state.update_phase("strategy", PhaseStatus.COMPLETED)

            return "strategy_completed"

        except Exception as e:
            self.state.add_error("strategy", str(e))
            self.state.update_phase("strategy", PhaseStatus.FAILED)
            return "failed"

    # =========================================================================
    # DEBATE 2: Direcao Estrategica
    # =========================================================================

    @listen("strategy_completed")
    def strategy_debate(self) -> str:
        """
        Debate 2: Direcao Estrategica.

        Participantes: Creative Strategist, Copywriter, Visual Storyteller
        Manager: Creative Director

        Questao Central: "Qual abordagem criativa vamos perseguir?"
        """
        self.state.add_log("Iniciando Debate 2: Estrategia")
        self.state.update_phase("debate_strategy", PhaseStatus.IN_PROGRESS)

        inputs = {
            "project_context": self._get_project_context(),
            "strategic_directions": str(self.state.strategic_directions),
        }

        try:
            crew = StrategyDebateCrew()
            result = crew.kickoff(inputs)

            self.state.strategy_debate_result = result.get("strategy_debate_result", "")

            self.state.add_log("Debate Estrategico concluido")
            self.state.update_phase("debate_strategy", PhaseStatus.COMPLETED)

            return "strategy_debate_completed"

        except Exception as e:
            self.state.add_error("debate_strategy", str(e))
            self.state.update_phase("debate_strategy", PhaseStatus.FAILED)
            return "failed"

    # =========================================================================
    # CHECKPOINT 1: Pos-Direcao Estrategica
    # =========================================================================

    @router(strategy_debate)
    def checkpoint1_router(self) -> str:
        """
        Router do Checkpoint 1.

        Verifica se a estrategia foi aprovada pelo humano.
        Se auto_approve=True, aprova automaticamente.
        """
        # Para desenvolvimento, auto-aprovar
        # Em producao, aguardar input humano
        if self._should_auto_approve():
            self.state.checkpoint1_approved = True
            self.state.checkpoint1_timestamp = datetime.now()
            self.state.add_log("Checkpoint 1: Auto-aprovado (modo desenvolvimento)")
            return "approved"

        # Aguardar aprovacao humana (implementar webhook/callback)
        if self.state.checkpoint1_approved:
            return "approved"
        else:
            return "revision_needed"

    @listen("approved")
    def proceed_to_scriptwriting(self) -> str:
        """Continua para criacao de roteiros apos aprovacao."""
        self.state.add_log("Checkpoint 1 aprovado, prosseguindo para roteiros")
        return "checkpoint1_approved"

    @listen("revision_needed")
    def handle_revision_request(self) -> str:
        """Trata solicitacao de revisao."""
        self.state.add_log("Checkpoint 1: Revisao solicitada")
        self.state.update_phase("checkpoint1", PhaseStatus.REQUIRES_REVISION)
        # Aqui implementar logica de revisao
        return "awaiting_revision"

    # =========================================================================
    # FASE 4: Criacao de Roteiros
    # =========================================================================

    @listen("checkpoint1_approved")
    def scriptwriting_phase(self) -> str:
        """
        Fase 4: Criacao de Roteiros.

        Copywriter cria roteiros baseados nos Creative Specs.
        """
        self.state.add_log("Iniciando Fase 4: Scriptwriting")
        self.state.update_phase("scriptwriting", PhaseStatus.IN_PROGRESS)

        num_scripts = self.state.scope.num_scripts if self.state.scope else 3

        try:
            crew = ScriptwritingCrew()
            all_results = []

            # Criar um roteiro por vez (pode ser paralelizado)
            for i in range(num_scripts):
                inputs = {
                    "project_context": self._get_project_context(),
                    "script_number": i + 1,
                    "total_scripts": num_scripts,
                    "strategic_direction": self.state.strategy_debate_result or "",
                    "diagnostic_synthesis": self.state.diagnostic_synthesis or "",
                }

                result = crew.kickoff(inputs)
                all_results.append(result)

            # Armazenar resultados
            self.state.add_log(f"{num_scripts} roteiros criados com sucesso")
            self.state.update_phase("scriptwriting", PhaseStatus.COMPLETED)

            return "scripts_completed"

        except Exception as e:
            self.state.add_error("scriptwriting", str(e))
            self.state.update_phase("scriptwriting", PhaseStatus.FAILED)
            return "failed"

    # =========================================================================
    # CHECKPOINT 2: Pos-Roteiros (OPCIONAL)
    # =========================================================================

    @router(scriptwriting_phase)
    def checkpoint2_router(self) -> str:
        """
        Router do Checkpoint 2 (OPCIONAL).

        O que revisar:
        - Os roteiros estao na voz da marca?
        - A mensagem esta clara?
        - As variacoes sao suficientemente distintas?

        Acoes possiveis: Aprovar / Solicitar reescrita / Adicionar variacoes
        """
        # Se checkpoint2 foi explicitamente pulado, continuar
        if self.state.checkpoint2_skipped:
            self.state.add_log("Checkpoint 2: Pulado (configuracao)")
            return "checkpoint2_skipped"

        # Para desenvolvimento, auto-aprovar
        if self._should_auto_approve():
            self.state.checkpoint2_approved = True
            self.state.add_log("Checkpoint 2: Auto-aprovado (modo desenvolvimento)")
            return "checkpoint2_approved"

        # Aguardar aprovacao humana
        if self.state.checkpoint2_approved:
            return "checkpoint2_approved"
        else:
            return "checkpoint2_revision_needed"

    @listen("checkpoint2_approved")
    @listen("checkpoint2_skipped")
    def proceed_to_storyboard(self) -> str:
        """Continua para storyboarding apos checkpoint 2."""
        self.state.add_log("Prosseguindo para Storyboarding")
        return "ready_for_storyboard"

    @listen("checkpoint2_revision_needed")
    def handle_checkpoint2_revision(self) -> str:
        """Trata solicitacao de revisao no checkpoint 2."""
        self.state.add_log("Checkpoint 2: Revisao de roteiros solicitada")
        self.state.update_phase("checkpoint2", PhaseStatus.REQUIRES_REVISION)
        return "awaiting_script_revision"

    # =========================================================================
    # FASE 5: Storyboarding
    # =========================================================================

    @listen("ready_for_storyboard")
    def storyboard_phase(self) -> str:
        """
        Fase 5: Storyboarding.

        Visual Storyteller cria storyboards para cada roteiro.
        """
        self.state.add_log("Iniciando Fase 5: Storyboarding")
        self.state.update_phase("storyboard", PhaseStatus.IN_PROGRESS)

        try:
            crew = StoryboardCrew()

            # Criar storyboard para cada script
            scripts_inputs = []
            num_scripts = self.state.scope.num_scripts if self.state.scope else 3

            for i in range(num_scripts):
                scripts_inputs.append({
                    "project_context": self._get_project_context(),
                    "script_number": i + 1,
                    "platform": self.state.scope.primary_platform if self.state.scope else "instagram_reels",
                })

            results = crew.kickoff_all_storyboards(scripts_inputs)

            self.state.add_log(f"{len(results)} storyboards criados")
            self.state.update_phase("storyboard", PhaseStatus.COMPLETED)

            return "storyboards_completed"

        except Exception as e:
            self.state.add_error("storyboard", str(e))
            self.state.update_phase("storyboard", PhaseStatus.FAILED)
            return "failed"

    # =========================================================================
    # FASE 6: Matriz de Testes
    # =========================================================================

    @listen("storyboards_completed")
    def testing_matrix_phase(self) -> str:
        """
        Fase 6: Matriz de Testes.

        Creative Strategist cria matriz de testes criativos.
        """
        self.state.add_log("Iniciando Fase 6: Testing Matrix")
        self.state.update_phase("testing_matrix", PhaseStatus.IN_PROGRESS)

        inputs = {
            "project_context": self._get_project_context(),
            "num_scripts": self.state.scope.num_scripts if self.state.scope else 3,
            "strategic_direction": self.state.strategy_debate_result or "",
        }

        try:
            crew = TestingMatrixCrew()
            result = crew.kickoff(inputs)

            self.state.add_log("Matriz de testes criada")
            self.state.update_phase("testing_matrix", PhaseStatus.COMPLETED)

            return "testing_matrix_completed"

        except Exception as e:
            self.state.add_error("testing_matrix", str(e))
            self.state.update_phase("testing_matrix", PhaseStatus.FAILED)
            return "failed"

    # =========================================================================
    # DEBATE 3: Variacoes e Testes
    # =========================================================================

    @listen("testing_matrix_completed")
    def variations_debate(self) -> str:
        """
        Debate 3: Variacoes e Testes.

        Participantes: Creative Strategist, Copywriter, Data Analyst
        Manager: Creative Director

        Questao Central: "Quais variacoes realmente testam hipoteses diferentes?"
        """
        self.state.add_log("Iniciando Debate 3: Variacoes")
        self.state.update_phase("debate_variations", PhaseStatus.IN_PROGRESS)

        inputs = {
            "project_context": self._get_project_context(),
            "scripts": "Scripts criados",  # Placeholder
            "hook_variations": str(self.state.hook_variations),
            "cta_variations": str(self.state.cta_variations),
            "storyboards": "Storyboards criados",  # Placeholder
        }

        try:
            crew = VariationsDebateCrew()
            result = crew.kickoff(inputs)

            self.state.variations_debate_result = result.get("variations_debate_result", "")

            self.state.add_log("Debate de Variacoes concluido")
            self.state.update_phase("debate_variations", PhaseStatus.COMPLETED)

            return "variations_debate_completed"

        except Exception as e:
            self.state.add_error("debate_variations", str(e))
            self.state.update_phase("debate_variations", PhaseStatus.FAILED)
            return "failed"

    # =========================================================================
    # FASE 7: QA & Compliance
    # =========================================================================

    @listen("variations_debate_completed")
    def qa_phase(self) -> str:
        """
        Fase 7: QA & Compliance.

        QA Guardian revisa todo o material.
        """
        self.state.add_log("Iniciando Fase 7: QA & Compliance")
        self.state.update_phase("qa", PhaseStatus.IN_PROGRESS)

        inputs = {
            "project_context": self._get_project_context(),
            "scripts": "Scripts para revisar",  # Placeholder
            "storyboards": "Storyboards para revisar",  # Placeholder
            "brand_guidelines": self._get_brand_guidelines(),
        }

        try:
            crew = QACrew()
            result = crew.kickoff(inputs)

            self.state.add_log("QA Review concluido")
            self.state.update_phase("qa", PhaseStatus.COMPLETED)

            return "qa_completed"

        except Exception as e:
            self.state.add_error("qa", str(e))
            self.state.update_phase("qa", PhaseStatus.FAILED)
            return "failed"

    # =========================================================================
    # DEBATE 4: Revisao Final
    # =========================================================================

    @listen("qa_completed")
    def final_review_debate(self) -> str:
        """
        Debate 4: Revisao Final.

        Todos os especialistas + QA Guardian.
        Manager: Creative Director

        Questao Central: "Isso esta pronto para producao?"
        """
        self.state.add_log("Iniciando Debate 4: Revisao Final")
        self.state.update_phase("debate_final", PhaseStatus.IN_PROGRESS)

        inputs = {
            "project_context": self._get_project_context(),
            "qa_report": "QA Report",  # Placeholder
            "qa_flags": "",
            "scripts_count": self.state.scope.num_scripts if self.state.scope else 3,
            "storyboards_count": self.state.scope.num_scripts if self.state.scope else 3,
            "testing_matrix": "Testing Matrix",  # Placeholder
        }

        try:
            crew = FinalReviewDebateCrew()
            result = crew.kickoff(inputs)

            self.state.final_review_result = result.get("final_review_result", "")

            self.state.add_log("Revisao Final concluida")
            self.state.update_phase("debate_final", PhaseStatus.COMPLETED)

            return "final_review_completed"

        except Exception as e:
            self.state.add_error("debate_final", str(e))
            self.state.update_phase("debate_final", PhaseStatus.FAILED)
            return "failed"

    # =========================================================================
    # CHECKPOINT 3: Revisao Final (OBRIGATORIO)
    # =========================================================================

    @router(final_review_debate)
    def checkpoint3_router(self) -> str:
        """
        Router do Checkpoint 3 (OBRIGATORIO).

        Este checkpoint DEVE ter aprovacao humana.
        """
        # Em producao, NUNCA auto-aprovar checkpoint 3
        # Para desenvolvimento, podemos auto-aprovar
        if self._should_auto_approve():
            self.state.checkpoint3_approved = True
            self.state.checkpoint3_timestamp = datetime.now()
            self.state.production_ready = True
            self.state.add_log("Checkpoint 3: Auto-aprovado (modo desenvolvimento)")
            return "approved_for_production"

        if self.state.checkpoint3_approved:
            self.state.production_ready = True
            return "approved_for_production"
        else:
            return "needs_adjustment"

    @listen("needs_adjustment")
    def handle_adjustment_request(self) -> str:
        """Trata solicitacao de ajuste no checkpoint 3."""
        self.state.add_log("Checkpoint 3: Ajustes solicitados")
        self.state.update_phase("checkpoint3", PhaseStatus.REQUIRES_REVISION)
        return "awaiting_adjustment"

    # =========================================================================
    # FASE 8: Empacotamento Final
    # =========================================================================

    @listen("approved_for_production")
    def packaging_phase(self) -> str:
        """
        Fase 8: Empacotamento Final.

        Creative Director compila todos os outputs.
        """
        self.state.add_log("Iniciando Fase 8: Empacotamento")
        self.state.update_phase("packaging", PhaseStatus.IN_PROGRESS)

        inputs = {
            "project_context": self._get_project_context(),
            "brief_summary": self._get_brief_summary(),
            "scripts_count": self.state.scope.num_scripts if self.state.scope else 3,
            "storyboards_count": self.state.scope.num_scripts if self.state.scope else 3,
            "strategic_decisions": self.state.strategy_debate_result or "",
            "qa_summary": self.state.final_review_result or "",
        }

        try:
            crew = PackagingCrew()
            result = crew.kickoff(inputs)

            self.state.add_log("Empacotamento concluido")
            self.state.update_phase("packaging", PhaseStatus.COMPLETED)

            return "pipeline_completed"

        except Exception as e:
            self.state.add_error("packaging", str(e))
            self.state.update_phase("packaging", PhaseStatus.FAILED)
            return "failed"

    @listen("pipeline_completed")
    def finalize(self) -> str:
        """Finaliza o pipeline com sucesso."""
        self.state.add_log("Pipeline concluido com sucesso!")
        self.state.update_phase("completed", PhaseStatus.APPROVED)
        return "success"

    @listen("failed")
    def handle_failure(self) -> str:
        """Trata falhas no pipeline."""
        self.state.add_log("Pipeline falhou - verifique os erros")
        return "failure"

    # =========================================================================
    # HELPERS
    # =========================================================================

    def _prepare_research_inputs(self) -> dict:
        """Prepara inputs para a fase de research."""
        brief = self.state.brief
        if not brief:
            return {}

        return {
            "product_name": brief.product_name,
            "product_description": brief.product_description,
            "target_audience": brief.target_audience,
            "objective": brief.objective,
            "platforms": [str(p) for p in brief.platforms],
            "competitor_references": brief.competitor_references or [],
        }

    def _get_project_context(self) -> str:
        """Retorna contexto do projeto como string."""
        brief = self.state.brief
        if not brief:
            return "Contexto nao disponivel"

        return f"""
        Produto: {brief.product_name}
        Descricao: {brief.product_description}
        Objetivo: {brief.objective}
        Publico: {brief.target_audience}
        Plataformas: {', '.join([str(p) for p in brief.platforms])}
        Budget: {brief.production_budget}
        """

    def _get_brand_guidelines(self) -> str:
        """Retorna guidelines da marca."""
        brief = self.state.brief
        if not brief:
            return ""

        guidelines = []
        if brief.brand_voice:
            guidelines.append(f"Tom de voz: {brief.brand_voice}")
        if brief.words_to_use:
            guidelines.append(f"Palavras a usar: {', '.join(brief.words_to_use)}")
        if brief.words_to_avoid:
            guidelines.append(f"Palavras a evitar: {', '.join(brief.words_to_avoid)}")
        if brief.approved_claims:
            guidelines.append(f"Claims aprovados: {', '.join(brief.approved_claims)}")

        return "\n".join(guidelines) if guidelines else "Sem guidelines especificas"

    def _get_brief_summary(self) -> str:
        """Retorna resumo do brief."""
        brief = self.state.brief
        if not brief:
            return "Brief nao disponivel"

        return f"{brief.product_name} - {brief.objective} - {brief.target_audience}"

    def _should_auto_approve(self) -> bool:
        """Verifica se deve auto-aprovar (modo desenvolvimento)."""
        # TODO: Implementar logica baseada em config/env
        # Por padrao, auto-aprovar para facilitar desenvolvimento
        return True
