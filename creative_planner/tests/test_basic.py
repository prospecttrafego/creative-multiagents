"""
Testes Basicos para o Creative Planner.

Testa os modelos, guardrails e configuracao basica.
"""

import pytest
from datetime import datetime

from creative_planner.models.inputs import (
    CampaignBrief,
    CampaignObjective,
    Platform,
    ProductionBudget,
    ToneOfVoice,
    ProjectScope,
)
from creative_planner.models.state import PipelineState, PhaseStatus
from creative_planner.models.outputs import CreativeSpec, Script
from creative_planner.guardrails import (
    validate_brief,
    validate_hypothesis,
    validate_script_structure,
    validate_variation_distinctness,
    validate_brand_compliance,
    GuardrailResult,
)


# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture
def valid_brief() -> CampaignBrief:
    """Brief valido para testes."""
    return CampaignBrief(
        objective=CampaignObjective.CONVERSION,
        product_name="TestApp",
        product_description="Um aplicativo de teste para validar o sistema de planejamento criativo.",
        target_audience="Desenvolvedores de software entre 25-40 anos interessados em automacao.",
        platforms=[Platform.INSTAGRAM_REELS, Platform.TIKTOK],
        production_budget=ProductionBudget.MEDIUM,
        timeline_days=7,
        brand_name="TestBrand",
        brand_voice=ToneOfVoice.RELATABLE,
        num_scripts_requested=3,
    )


@pytest.fixture
def pipeline_state() -> PipelineState:
    """Estado inicial do pipeline."""
    return PipelineState(campaign_id="test-001")


# =============================================================================
# Testes de Models - Inputs
# =============================================================================


class TestCampaignBrief:
    """Testes para CampaignBrief."""

    def test_create_valid_brief(self, valid_brief: CampaignBrief):
        """Deve criar brief valido."""
        assert valid_brief.product_name == "TestApp"
        assert valid_brief.objective == CampaignObjective.CONVERSION
        assert len(valid_brief.platforms) == 2

    def test_brief_default_values(self, valid_brief: CampaignBrief):
        """Deve ter valores default corretos."""
        assert valid_brief.num_scripts_requested == 3
        assert valid_brief.max_hook_variations == 3
        assert valid_brief.max_cta_variations == 3

    def test_brief_requires_platforms(self):
        """Deve exigir pelo menos uma plataforma."""
        with pytest.raises(ValueError):
            CampaignBrief(
                objective=CampaignObjective.AWARENESS,
                product_name="Test",
                product_description="Teste",
                target_audience="Teste",
                platforms=[],  # Vazio - deve falhar
                production_budget=ProductionBudget.LOW,
                timeline_days=7,
            )

    def test_brief_timeline_limits(self):
        """Deve respeitar limites de timeline."""
        with pytest.raises(ValueError):
            CampaignBrief(
                objective=CampaignObjective.AWARENESS,
                product_name="Test",
                product_description="Teste",
                target_audience="Teste",
                platforms=[Platform.TIKTOK],
                production_budget=ProductionBudget.LOW,
                timeline_days=100,  # Excede limite de 90
            )


class TestProjectScope:
    """Testes para ProjectScope."""

    def test_create_scope(self):
        """Deve criar escopo valido."""
        scope = ProjectScope(
            num_scripts=3,
            platforms_priority=[Platform.INSTAGRAM_REELS, Platform.TIKTOK],
            primary_platform=Platform.INSTAGRAM_REELS,
            variation_depth="medium",
            estimated_tests=9,
            target_duration_seconds=30,
        )
        assert scope.num_scripts == 3
        assert scope.variation_depth == "medium"

    def test_scope_variation_depth_validation(self):
        """Deve validar valores de variation_depth."""
        with pytest.raises(ValueError):
            ProjectScope(
                num_scripts=3,
                platforms_priority=[Platform.TIKTOK],
                primary_platform=Platform.TIKTOK,
                variation_depth="invalid",  # Invalido
                estimated_tests=9,
                target_duration_seconds=30,
            )


# =============================================================================
# Testes de Models - State
# =============================================================================


class TestPipelineState:
    """Testes para PipelineState."""

    def test_initial_state(self, pipeline_state: PipelineState):
        """Deve inicializar com valores default."""
        assert pipeline_state.current_phase == "intake"
        assert pipeline_state.status == PhaseStatus.PENDING
        assert len(pipeline_state.logs) == 0
        assert len(pipeline_state.errors) == 0

    def test_update_phase(self, pipeline_state: PipelineState):
        """Deve atualizar fase corretamente."""
        pipeline_state.update_phase("research", PhaseStatus.IN_PROGRESS)
        assert pipeline_state.current_phase == "research"
        assert pipeline_state.status == PhaseStatus.IN_PROGRESS

    def test_add_log(self, pipeline_state: PipelineState):
        """Deve adicionar logs corretamente."""
        pipeline_state.add_log("Teste de log")
        assert len(pipeline_state.logs) == 1
        assert "Teste de log" in pipeline_state.logs[0]

    def test_add_error(self, pipeline_state: PipelineState):
        """Deve registrar erros corretamente."""
        pipeline_state.add_error("test_phase", "Erro de teste", {"key": "value"})
        assert len(pipeline_state.errors) == 1
        assert pipeline_state.errors[0]["phase"] == "test_phase"
        assert pipeline_state.errors[0]["error"] == "Erro de teste"


# =============================================================================
# Testes de Guardrails
# =============================================================================


class TestValidateBrief:
    """Testes para validate_brief."""

    def test_valid_brief(self, valid_brief: CampaignBrief):
        """Deve validar brief correto."""
        result = validate_brief(valid_brief)
        assert result.is_valid

    def test_brief_short_description_warning(self):
        """Deve alertar sobre descricao curta."""
        brief = CampaignBrief(
            objective=CampaignObjective.AWARENESS,
            product_name="Test",
            product_description="Curto",  # Muito curto
            target_audience="Teste de publico alvo",
            platforms=[Platform.TIKTOK],
            production_budget=ProductionBudget.LOW,
            timeline_days=7,
        )
        result = validate_brief(brief)
        assert len(result.warnings) > 0

    def test_brief_high_scripts_warning(self):
        """Deve alertar sobre muitos scripts."""
        brief = CampaignBrief(
            objective=CampaignObjective.CONVERSION,
            product_name="Test Product",
            product_description="Descricao completa do produto para teste",
            target_audience="Publico alvo detalhado",
            platforms=[Platform.INSTAGRAM_REELS],
            production_budget=ProductionBudget.HIGH,
            timeline_days=14,
            num_scripts_requested=8,  # Muitos scripts
        )
        result = validate_brief(brief)
        assert any("scripts" in w.field for w in result.warnings)


class TestValidateHypothesis:
    """Testes para validate_hypothesis."""

    def test_valid_hypothesis(self):
        """Deve validar hipotese bem estruturada."""
        hypothesis = """
        Acreditamos que testar um gancho com pergunta direta tera maior CTR
        porque gera curiosidade imediata. Vamos medir o CTR e thumb-stop rate.
        """
        result = validate_hypothesis(hypothesis)
        assert result.is_valid

    def test_empty_hypothesis(self):
        """Deve rejeitar hipotese vazia."""
        result = validate_hypothesis("")
        assert not result.is_valid

    def test_hypothesis_missing_metric(self):
        """Deve alertar sobre metrica ausente."""
        hypothesis = "Testar gancho diferente porque pode funcionar melhor."
        result = validate_hypothesis(hypothesis)
        assert any("metrica" in w.message.lower() for w in result.warnings)


class TestValidateScriptStructure:
    """Testes para validate_script_structure."""

    def test_valid_script(self):
        """Deve validar script com estrutura correta."""
        script = """
        [HOOK - 0:00-0:03]
        Voce sabia que 80% das pessoas desistem de treinar?

        [CORPO - 0:03-0:25]
        Com o FitApp, voce tem treinos de 15 minutos que se adaptam a sua rotina.

        [CTA - 0:25-0:30]
        Baixe agora e comece sua transformacao. Link na bio!
        """
        result = validate_script_structure(script, "instagram_reels")
        assert result.is_valid

    def test_script_too_short(self):
        """Deve rejeitar script muito curto."""
        result = validate_script_structure("Oi", "tiktok")
        assert not result.is_valid

    def test_script_estimates_duration(self):
        """Deve estimar duracao do script."""
        script = "Uma frase de teste com algumas palavras para calcular duracao."
        result = validate_script_structure(script, "tiktok")
        assert "estimated_duration_seconds" in result.metadata


class TestValidateVariationDistinctness:
    """Testes para validate_variation_distinctness."""

    def test_distinct_variations(self):
        """Deve validar variacoes distintas."""
        variations = [
            "Voce sabia que pode treinar em 15 minutos?",
            "Chega de desculpas! Treino rapido agora.",
            "3 exercicios que vao mudar sua rotina.",
        ]
        result = validate_variation_distinctness(variations, "hook")
        assert result.is_valid
        assert len(result.warnings) == 0

    def test_similar_variations(self):
        """Deve alertar sobre variacoes similares."""
        variations = [
            "Voce sabia que pode treinar em casa?",
            "Voce sabia que pode treinar em casa agora?",
        ]
        result = validate_variation_distinctness(variations, "hook")
        assert any("similares" in w.message for w in result.warnings)

    def test_single_variation(self):
        """Deve alertar sobre variacao unica."""
        variations = ["Apenas uma variacao"]
        result = validate_variation_distinctness(variations, "hook")
        assert len(result.warnings) > 0


class TestValidateBrandCompliance:
    """Testes para validate_brand_compliance."""

    def test_compliant_content(self):
        """Deve validar conteudo em compliance."""
        content = "Inicie sua jornada de treinos no seu ritmo, em casa."
        result = validate_brand_compliance(
            content,
            words_to_avoid=["facil", "milagre"],
            words_to_use=["jornada", "seu ritmo"],
        )
        assert result.is_valid

    def test_forbidden_words(self):
        """Deve detectar palavras proibidas."""
        content = "Emagrecer nunca foi tao facil!"
        result = validate_brand_compliance(
            content,
            words_to_avoid=["facil", "emagrecer"],
        )
        assert not result.is_valid
        assert len(result.errors) > 0

    def test_risky_claims(self):
        """Deve alertar sobre claims arriscados."""
        content = "Resultados garantidos em 7 dias ou seu dinheiro de volta!"
        result = validate_brand_compliance(content)
        assert any("claim" in w.message.lower() for w in result.warnings)


# =============================================================================
# Testes de Integracao Basica
# =============================================================================


class TestBasicIntegration:
    """Testes de integracao basica."""

    def test_brief_to_state(self, valid_brief: CampaignBrief):
        """Deve conseguir associar brief ao state."""
        state = PipelineState(campaign_id="test-001")
        state.brief = valid_brief
        assert state.brief.product_name == "TestApp"

    def test_state_flow(self, valid_brief: CampaignBrief):
        """Deve atualizar state atraves do fluxo."""
        state = PipelineState(campaign_id="test-001")
        state.brief = valid_brief

        # Simular fluxo
        state.update_phase("intake", PhaseStatus.IN_PROGRESS)
        state.add_log("Iniciando intake")

        state.update_phase("intake", PhaseStatus.COMPLETED)
        state.add_log("Intake concluido")

        state.update_phase("research", PhaseStatus.IN_PROGRESS)
        state.trend_report = "Relatorio de tendencias mock"

        assert state.current_phase == "research"
        assert len(state.logs) == 2
        assert state.trend_report is not None


# =============================================================================
# Testes de Configuracao
# =============================================================================


class TestConfiguration:
    """Testes de configuracao do sistema."""

    def test_import_main_modules(self):
        """Deve importar modulos principais."""
        from creative_planner import models
        from creative_planner import config
        from creative_planner import guardrails

        assert models is not None
        assert config is not None
        assert guardrails is not None

    def test_import_crews(self):
        """Deve importar crews."""
        from creative_planner.crews import (
            ResearchCrew,
            StrategyCrew,
            ScriptwritingCrew,
            StoryboardCrew,
            TestingMatrixCrew,
            QACrew,
            PackagingCrew,
        )

        assert ResearchCrew is not None
        assert PackagingCrew is not None

    def test_import_flow(self):
        """Deve importar flow principal."""
        from creative_planner.flows import CreativePipelineFlow

        assert CreativePipelineFlow is not None
