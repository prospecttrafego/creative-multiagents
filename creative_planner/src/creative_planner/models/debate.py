"""
Modelos para Debates Estruturados.

Define os tipos de dados para os 4 debates do sistema.
"""

from typing import Optional, List
from pydantic import BaseModel, Field


class AgentPerspective(BaseModel):
    """
    Perspectiva de um agente em um debate.

    Cada agente apresenta sua visao sobre a questao central do debate.
    """

    agent_role: str = Field(..., description="Role do agente")
    position: str = Field(..., description="Posicao principal do agente")
    supporting_evidence: List[str] = Field(
        default_factory=list, description="Evidencias que suportam a posicao"
    )
    concerns: List[str] = Field(
        default_factory=list, description="Preocupacoes ou riscos identificados"
    )
    recommendations: List[str] = Field(
        default_factory=list, description="Recomendacoes do agente"
    )


class DissentingOpinion(BaseModel):
    """
    Opiniao divergente registrada.

    Quando o Creative Director toma uma decisao que um agente discorda,
    a opiniao divergente e documentada.
    """

    agent_role: str = Field(..., description="Role do agente que discorda")
    position: str = Field(..., description="Posicao do agente")
    rationale: str = Field(..., description="Justificativa da discordancia")
    debate_id: str = Field(..., description="ID do debate em que ocorreu")
    acknowledged: bool = Field(
        default=True, description="Se a opiniao foi reconhecida pelo Director"
    )


class DebateResult(BaseModel):
    """
    Resultado de um debate estruturado.

    Consolida as perspectivas, decisoes e proximos passos.
    """

    debate_id: str = Field(..., description="Identificador unico do debate")
    debate_name: str = Field(
        ...,
        description="Nome do debate (Diagnostico, Direcao, Variacoes, Revisao Final)",
    )
    central_question: str = Field(
        ..., description="Questao central que o debate responde"
    )

    # Perspectivas dos agentes
    perspectives: List[AgentPerspective] = Field(
        ..., description="Perspectivas de cada agente participante"
    )

    # Sintese do Creative Director
    convergences: List[str] = Field(
        ..., description="Pontos onde todos concordam (viram fundacoes)"
    )
    divergences: List[str] = Field(
        ..., description="Pontos de desacordo identificados"
    )

    # Decisoes
    director_decision: str = Field(
        ..., description="Decisao final do Creative Director"
    )
    decision_rationale: str = Field(
        ..., description="Justificativa da decisao"
    )
    dissenting_opinions: List[DissentingOpinion] = Field(
        default_factory=list, description="Opinioes divergentes registradas"
    )

    # Outputs
    hypotheses_generated: List[str] = Field(
        default_factory=list, description="Hipoteses geradas pelo debate"
    )
    action_items: List[str] = Field(
        default_factory=list, description="Itens de acao para proxima fase"
    )

    # Metadata
    debate_duration_minutes: Optional[int] = Field(
        default=None, description="Duracao do debate em minutos"
    )
    consensus_reached: bool = Field(
        default=False, description="Se houve consenso total"
    )


class DebateContext(BaseModel):
    """
    Contexto para iniciar um debate.

    Fornece informacoes necessarias para o debate.
    """

    debate_name: str = Field(..., description="Nome do debate")
    central_question: str = Field(..., description="Questao central a responder")
    participants: List[str] = Field(..., description="Roles dos participantes")
    manager: str = Field(default="Creative Director", description="Role do manager")
    input_documents: List[str] = Field(
        default_factory=list, description="Documentos de input para o debate"
    )
    time_limit_minutes: Optional[int] = Field(
        default=None, description="Limite de tempo em minutos"
    )
    rules: List[str] = Field(
        default_factory=list,
        description="Regras especificas do debate",
    )


# Regras padrao para todos os debates
DEFAULT_DEBATE_RULES = [
    "Cada agente DEVE defender sua perspectiva - consenso facil e suspeito",
    "Divergencia e documentada - decisao do Director registrada com 'voto vencido'",
    "Debates tem timebox - o Director pode forcar decisao se improdutivo",
    "Nenhuma ideia morre sem defesa - quem propos tem direito de argumentar",
    "O objetivo e a melhor solucao, nao 'ter razao'",
]
