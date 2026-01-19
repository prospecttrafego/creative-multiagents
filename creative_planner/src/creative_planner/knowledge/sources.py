"""
Knowledge Sources - Fontes de Conhecimento Nativas do CrewAI.

Utiliza as classes nativas do CrewAI para gerenciar conhecimento:
- TextFileKnowledgeSource para arquivos markdown
- StringKnowledgeSource para conteudo dinamico

Isso substitui o KnowledgeBaseTool customizado por uma integracao
nativa mais eficiente.
"""

import os
from pathlib import Path
from typing import Optional
from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource
from crewai.knowledge.source.string_knowledge_source import StringKnowledgeSource


# Diretorio base do knowledge - usado para definir o diretorio de trabalho
KNOWLEDGE_DIR = Path(__file__).parent


def _get_text_source(filename: str, chunk_size: int = 1000, chunk_overlap: int = 100) -> TextFileKnowledgeSource:
    """
    Cria TextFileKnowledgeSource com o diretorio correto.

    CrewAI espera que os arquivos estejam em um diretorio 'knowledge'.
    Usamos o parametro metadata para passar o caminho correto.
    """
    # Muda para o diretorio pai do knowledge para que CrewAI encontre knowledge/filename
    parent_dir = KNOWLEDGE_DIR.parent
    original_cwd = os.getcwd()

    try:
        os.chdir(parent_dir)
        return TextFileKnowledgeSource(
            file_paths=[filename],
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
    finally:
        os.chdir(original_cwd)


def get_creative_frameworks_source() -> TextFileKnowledgeSource:
    """
    Retorna fonte de conhecimento com frameworks criativos.

    Conteudo:
    - PAS (Problem-Agitate-Solution)
    - AIDA (Attention-Interest-Desire-Action)
    - BAB (Before-After-Bridge)
    - HSO (Hook-Story-Offer)
    - FAB (Features-Advantages-Benefits)
    - 4Ps (Promise-Picture-Proof-Push)
    """
    return _get_text_source("creative_frameworks.md")


def get_platform_specs_source() -> TextFileKnowledgeSource:
    """
    Retorna fonte de conhecimento com especificacoes de plataformas.

    Conteudo:
    - TikTok (duracoes, safe zones, formatos)
    - Instagram Reels (specs tecnicas)
    - YouTube Shorts (requisitos)
    - Facebook Reels (guidelines)
    """
    return _get_text_source("platform_specs.md")


def get_hook_patterns_source() -> TextFileKnowledgeSource:
    """
    Retorna fonte de conhecimento com patterns de ganchos.

    Conteudo:
    - Tipos de ganchos (curiosidade, controversia, beneficio, etc.)
    - Exemplos por categoria
    - Quando usar cada tipo
    """
    return _get_text_source("hook_patterns.md")


def get_editorial_playbook_source() -> TextFileKnowledgeSource:
    """
    Retorna fonte de conhecimento com playbook editorial.

    Conteudo:
    - Tom de voz
    - Palavras a usar/evitar
    - Guidelines visuais
    - Claims aprovados
    """
    return _get_text_source("editorial_playbook.md")


def get_all_knowledge_sources() -> list:
    """
    Retorna todas as fontes de conhecimento para uso em crews.

    Uso:
        crew = Crew(
            agents=[...],
            tasks=[...],
            knowledge_sources=get_all_knowledge_sources(),
        )
    """
    return [
        get_creative_frameworks_source(),
        get_platform_specs_source(),
        get_hook_patterns_source(),
        get_editorial_playbook_source(),
    ]


def get_knowledge_for_role(role: str) -> list:
    """
    Retorna fontes de conhecimento relevantes para um role especifico.

    Args:
        role: O role do agente (copywriter, strategist, etc.)

    Returns:
        Lista de fontes de conhecimento relevantes para o role
    """
    role_lower = role.lower()

    # Mapeamento de roles para conhecimentos relevantes
    if role_lower in ["copywriter", "senior_copywriter"]:
        return [
            get_creative_frameworks_source(),
            get_hook_patterns_source(),
            get_editorial_playbook_source(),
        ]

    elif role_lower in ["visual_storyteller", "art_director"]:
        return [
            get_platform_specs_source(),
            get_editorial_playbook_source(),
        ]

    elif role_lower in ["creative_strategist", "strategist"]:
        return [
            get_creative_frameworks_source(),
            get_platform_specs_source(),
            get_hook_patterns_source(),
        ]

    elif role_lower in ["trend_hunter"]:
        return [
            get_platform_specs_source(),
            get_hook_patterns_source(),
        ]

    elif role_lower in ["competitive_analyst", "data_analyst"]:
        return [
            get_platform_specs_source(),
        ]

    elif role_lower in ["qa_guardian", "compliance"]:
        return [
            get_editorial_playbook_source(),
            get_platform_specs_source(),
        ]

    # Default: retorna todas as fontes
    return get_all_knowledge_sources()


def create_campaign_context_source(
    brand_guidelines: Optional[str] = None,
    previous_winners: Optional[str] = None,
    previous_losers: Optional[str] = None,
    competitor_intel: Optional[str] = None,
) -> Optional[StringKnowledgeSource]:
    """
    Cria fonte de conhecimento dinamica com contexto especifico da campanha.

    Args:
        brand_guidelines: Guidelines da marca
        previous_winners: Criativos que performaram bem
        previous_losers: Criativos que nao performaram
        competitor_intel: Inteligencia competitiva

    Returns:
        StringKnowledgeSource com o contexto ou None se vazio
    """
    sections = []

    if brand_guidelines:
        sections.append(f"## Brand Guidelines\n{brand_guidelines}")

    if previous_winners:
        sections.append(f"## Previous Winners (What Worked)\n{previous_winners}")

    if previous_losers:
        sections.append(f"## Previous Losers (What to Avoid)\n{previous_losers}")

    if competitor_intel:
        sections.append(f"## Competitive Intelligence\n{competitor_intel}")

    if not sections:
        return None

    content = "\n\n".join(sections)

    return StringKnowledgeSource(
        content=content,
        chunk_size=500,
        chunk_overlap=50,
    )
