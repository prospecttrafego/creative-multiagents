"""
Guardrails de Validacao para o Creative Planner.

Funcoes de validacao para garantir qualidade dos outputs
e aderencia aos constraints definidos no sistema.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum

from creative_planner.models.inputs import CampaignBrief
from creative_planner.models.outputs import Script, HookVariation, CreativeSpec


class ValidationSeverity(str, Enum):
    """Severidade da validacao."""

    ERROR = "error"  # Bloqueia execucao
    WARNING = "warning"  # Alerta mas permite continuar
    INFO = "info"  # Informativo apenas


@dataclass
class ValidationIssue:
    """Uma issue de validacao encontrada."""

    field: str
    message: str
    severity: ValidationSeverity
    suggestion: Optional[str] = None


@dataclass
class GuardrailResult:
    """Resultado de uma validacao de guardrail."""

    is_valid: bool
    issues: List[ValidationIssue] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_error(self, field: str, message: str, suggestion: Optional[str] = None) -> None:
        """Adiciona um erro."""
        self.issues.append(ValidationIssue(
            field=field,
            message=message,
            severity=ValidationSeverity.ERROR,
            suggestion=suggestion,
        ))
        self.is_valid = False

    def add_warning(self, field: str, message: str, suggestion: Optional[str] = None) -> None:
        """Adiciona um warning."""
        self.issues.append(ValidationIssue(
            field=field,
            message=message,
            severity=ValidationSeverity.WARNING,
            suggestion=suggestion,
        ))

    def add_info(self, field: str, message: str) -> None:
        """Adiciona uma informacao."""
        self.issues.append(ValidationIssue(
            field=field,
            message=message,
            severity=ValidationSeverity.INFO,
        ))

    @property
    def errors(self) -> List[ValidationIssue]:
        """Retorna apenas os erros."""
        return [i for i in self.issues if i.severity == ValidationSeverity.ERROR]

    @property
    def warnings(self) -> List[ValidationIssue]:
        """Retorna apenas os warnings."""
        return [i for i in self.issues if i.severity == ValidationSeverity.WARNING]


def validate_brief(brief: CampaignBrief) -> GuardrailResult:
    """
    Valida o brief de campanha.

    Verifica:
    - Campos obrigatorios preenchidos
    - Valores dentro de limites aceitaveis
    - Consistencia entre campos
    """
    result = GuardrailResult(is_valid=True)

    # Validar produto
    if not brief.product_name or len(brief.product_name) < 2:
        result.add_error(
            "product_name",
            "Nome do produto muito curto ou vazio",
            "Fornecer nome do produto com pelo menos 2 caracteres",
        )

    if not brief.product_description or len(brief.product_description) < 20:
        result.add_warning(
            "product_description",
            "Descricao do produto muito curta",
            "Recomendamos uma descricao com pelo menos 20 caracteres para melhores resultados",
        )

    # Validar publico-alvo
    if not brief.target_audience or len(brief.target_audience) < 10:
        result.add_warning(
            "target_audience",
            "Descricao do publico-alvo muito curta",
            "Quanto mais detalhada a descricao do publico, melhores os criativos",
        )

    # Validar plataformas
    if not brief.platforms or len(brief.platforms) == 0:
        result.add_error(
            "platforms",
            "Pelo menos uma plataforma deve ser selecionada",
        )

    # Validar escopo
    if brief.num_scripts_requested > 5:
        result.add_warning(
            "num_scripts_requested",
            f"Quantidade alta de scripts ({brief.num_scripts_requested})",
            "Considere reduzir para 3-5 scripts para manter qualidade",
        )

    # Validar timeline
    if brief.timeline_days < 3:
        result.add_warning(
            "timeline_days",
            "Timeline muito curta (menos de 3 dias)",
            "Recomendamos pelo menos 3 dias para producao de qualidade",
        )

    # Validar duracao
    if brief.max_duration_seconds and brief.max_duration_seconds < 10:
        result.add_warning(
            "max_duration_seconds",
            "Duracao muito curta para desenvolver narrativa",
            "Videos muito curtos limitam a capacidade de storytelling",
        )

    return result


def validate_hypothesis(hypothesis: str) -> GuardrailResult:
    """
    Valida uma hipotese de teste.

    Uma hipotese valida deve responder:
    1. O que estamos testando?
    2. Por que acreditamos que pode funcionar?
    3. Como saberemos se funcionou?
    """
    result = GuardrailResult(is_valid=True)

    if not hypothesis or len(hypothesis) < 20:
        result.add_error(
            "hypothesis",
            "Hipotese muito curta ou vazia",
            "Uma hipotese deve descrever claramente o que esta sendo testado",
        )
        return result

    hypothesis_lower = hypothesis.lower()

    # Verificar se tem estrutura de hipotese
    has_test_element = any(word in hypothesis_lower for word in [
        "testar", "test", "verificar", "validar", "comparar",
        "acreditamos", "believe", "hypothesize", "hipotese",
    ])

    has_rationale = any(word in hypothesis_lower for word in [
        "porque", "because", "pois", "uma vez que", "dado que",
        "since", "as", "due to", "racional",
    ])

    has_metric = any(word in hypothesis_lower for word in [
        "ctr", "cvr", "roas", "cac", "taxa", "rate", "conversao",
        "clique", "view", "retencao", "engajamento", "kpi",
    ])

    if not has_test_element:
        result.add_warning(
            "hypothesis",
            "Hipotese nao indica claramente o que esta sendo testado",
            "Inclua palavras como 'testar', 'verificar', 'validar'",
        )

    if not has_rationale:
        result.add_warning(
            "hypothesis",
            "Hipotese nao inclui racional (por que acreditamos nisso)",
            "Adicione 'porque' seguido da justificativa",
        )

    if not has_metric:
        result.add_warning(
            "hypothesis",
            "Hipotese nao menciona metrica de sucesso",
            "Inclua o KPI que sera usado para medir sucesso",
        )

    return result


def validate_script_structure(script_content: str, platform: str = "instagram_reels") -> GuardrailResult:
    """
    Valida a estrutura de um roteiro.

    Verifica:
    - Presenca de gancho (hook)
    - Presenca de corpo
    - Presenca de CTA
    - Duracao estimada compativel com plataforma
    """
    result = GuardrailResult(is_valid=True)

    if not script_content or len(script_content) < 50:
        result.add_error(
            "script_content",
            "Roteiro muito curto ou vazio",
            "Um roteiro deve ter pelo menos 50 caracteres",
        )
        return result

    script_lower = script_content.lower()

    # Verificar partes do roteiro
    has_hook_section = any(marker in script_lower for marker in [
        "hook", "gancho", "[0:00", "[00:00", "abertura", "intro",
    ])

    has_body_section = any(marker in script_lower for marker in [
        "corpo", "body", "desenvolvimento", "main", "middle",
    ])

    has_cta_section = any(marker in script_lower for marker in [
        "cta", "call to action", "chamada", "encerramento", "final",
        "clique", "link", "bio", "saiba mais", "confira",
    ])

    if not has_hook_section:
        result.add_warning(
            "script_content",
            "Roteiro nao tem secao de gancho (hook) claramente marcada",
            "Adicione marcador [HOOK] ou [GANCHO] no inicio",
        )

    if not has_cta_section:
        result.add_warning(
            "script_content",
            "Roteiro nao tem CTA claramente marcado",
            "Adicione chamada para acao explicita no final",
        )

    # Estimar duracao (aproximadamente 2.5 palavras por segundo)
    word_count = len(script_content.split())
    estimated_seconds = word_count / 2.5

    # Limites por plataforma
    platform_limits = {
        "tiktok": (5, 60),
        "instagram_reels": (5, 90),
        "youtube_shorts": (5, 60),
        "youtube": (30, 600),
        "facebook": (15, 120),
    }

    min_duration, max_duration = platform_limits.get(platform, (5, 120))

    if estimated_seconds < min_duration:
        result.add_info(
            "script_content",
            f"Roteiro pode ser muito curto para {platform} (~{estimated_seconds:.0f}s estimados)",
        )

    if estimated_seconds > max_duration:
        result.add_warning(
            "script_content",
            f"Roteiro pode ser muito longo para {platform} (~{estimated_seconds:.0f}s estimados, max: {max_duration}s)",
            "Considere reduzir o texto ou dividir em partes",
        )

    result.metadata["estimated_duration_seconds"] = estimated_seconds
    result.metadata["word_count"] = word_count

    return result


def validate_variation_distinctness(
    variations: List[str],
    variation_type: str = "hook"
) -> GuardrailResult:
    """
    Valida se as variacoes sao suficientemente distintas.

    Verifica:
    - Numero minimo de variacoes
    - Variacoes nao sao muito similares entre si
    - Cada variacao testa algo diferente
    """
    result = GuardrailResult(is_valid=True)

    if not variations:
        result.add_error(
            "variations",
            f"Nenhuma variacao de {variation_type} fornecida",
        )
        return result

    if len(variations) < 2:
        result.add_warning(
            "variations",
            f"Apenas {len(variations)} variacao de {variation_type}",
            "Recomendamos pelo menos 2 variacoes para testes A/B",
        )

    # Verificar similaridade entre variacoes
    def similarity_ratio(s1: str, s2: str) -> float:
        """Calcula ratio de similaridade simples."""
        s1_words = set(s1.lower().split())
        s2_words = set(s2.lower().split())
        if not s1_words or not s2_words:
            return 0.0
        intersection = len(s1_words & s2_words)
        union = len(s1_words | s2_words)
        return intersection / union if union > 0 else 0.0

    for i, var1 in enumerate(variations):
        for j, var2 in enumerate(variations[i + 1:], i + 1):
            similarity = similarity_ratio(var1, var2)
            if similarity > 0.7:
                result.add_warning(
                    "variations",
                    f"Variacoes {i + 1} e {j + 1} sao muito similares ({similarity:.0%})",
                    "Variacoes muito similares nao testam hipoteses diferentes",
                )

    result.metadata["variation_count"] = len(variations)

    return result


def validate_production_viability(
    storyboard: str,
    budget_level: str = "medium"
) -> GuardrailResult:
    """
    Valida viabilidade de producao do storyboard.

    Verifica:
    - Complexidade compativel com budget
    - Recursos necessarios
    - Alertas sobre elementos dificeis
    """
    result = GuardrailResult(is_valid=True)

    if not storyboard:
        result.add_error(
            "storyboard",
            "Storyboard vazio",
        )
        return result

    storyboard_lower = storyboard.lower()

    # Elementos de alta complexidade
    high_complexity_elements = [
        ("efeitos especiais", ["vfx", "efeitos especiais", "cgi", "animacao 3d"]),
        ("locacoes externas", ["externa", "outdoor", "locacao", "praia", "montanha"]),
        ("elenco grande", ["grupo", "multidao", "varias pessoas", "equipe"]),
        ("equipamento especial", ["drone", "steady", "grua", "iluminacao complexa"]),
    ]

    complexity_flags = []
    for element_name, keywords in high_complexity_elements:
        if any(kw in storyboard_lower for kw in keywords):
            complexity_flags.append(element_name)

    # Avaliar com base no budget
    budget_limits = {
        "low": 0,  # UGC apenas
        "medium": 2,  # Ate 2 elementos complexos
        "high": 5,  # Sem limite pratico
    }

    max_complexity = budget_limits.get(budget_level, 2)

    if len(complexity_flags) > max_complexity:
        result.add_warning(
            "storyboard",
            f"Storyboard pode exceder budget ({len(complexity_flags)} elementos complexos detectados)",
            f"Elementos: {', '.join(complexity_flags)}. Considere simplificar para budget '{budget_level}'",
        )

    if complexity_flags:
        result.add_info(
            "storyboard",
            f"Elementos que requerem atencao: {', '.join(complexity_flags)}",
        )

    result.metadata["complexity_elements"] = complexity_flags
    result.metadata["complexity_count"] = len(complexity_flags)

    return result


def validate_brand_compliance(
    content: str,
    words_to_avoid: Optional[List[str]] = None,
    words_to_use: Optional[List[str]] = None,
    approved_claims: Optional[List[str]] = None
) -> GuardrailResult:
    """
    Valida compliance com guidelines da marca.

    Verifica:
    - Palavras proibidas
    - Palavras recomendadas presentes
    - Claims nao autorizados
    """
    result = GuardrailResult(is_valid=True)

    if not content:
        result.add_error("content", "Conteudo vazio para validacao")
        return result

    content_lower = content.lower()

    # Verificar palavras a evitar
    if words_to_avoid:
        found_forbidden = []
        for word in words_to_avoid:
            if word.lower() in content_lower:
                found_forbidden.append(word)

        if found_forbidden:
            result.add_error(
                "content",
                f"Palavras proibidas encontradas: {', '.join(found_forbidden)}",
                "Remover ou substituir estas palavras",
            )

    # Verificar palavras recomendadas
    if words_to_use:
        missing_recommended = []
        for word in words_to_use:
            if word.lower() not in content_lower:
                missing_recommended.append(word)

        if missing_recommended and len(missing_recommended) == len(words_to_use):
            result.add_warning(
                "content",
                f"Nenhuma palavra recomendada usada. Considere incluir: {', '.join(words_to_use[:3])}...",
            )

    # Verificar claims potencialmente problematicos
    risky_claim_patterns = [
        "melhor do mercado",
        "garantido",
        "100%",
        "nunca falha",
        "milagroso",
        "instantaneo",
        "sem efeitos colaterais",
        "aprovado por medicos",
        "comprovado cientificamente",
    ]

    found_risky = []
    for pattern in risky_claim_patterns:
        if pattern in content_lower:
            found_risky.append(pattern)

    if found_risky:
        # Verificar se claim esta na lista de aprovados
        for claim in found_risky:
            if approved_claims and claim not in [c.lower() for c in approved_claims]:
                result.add_warning(
                    "content",
                    f"Claim potencialmente problematico: '{claim}'",
                    "Verificar se este claim esta aprovado antes de usar",
                )

    result.metadata["forbidden_found"] = words_to_avoid or []
    result.metadata["risky_claims"] = found_risky

    return result
