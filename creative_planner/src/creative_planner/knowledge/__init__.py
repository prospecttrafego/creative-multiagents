"""
Knowledge Base para o Creative Planner.

Exporta fontes de conhecimento nativas do CrewAI e utilitarios.
"""

from creative_planner.knowledge.sources import (
    get_all_knowledge_sources,
    get_knowledge_for_role,
    get_creative_frameworks_source,
    get_platform_specs_source,
    get_hook_patterns_source,
    get_editorial_playbook_source,
    create_campaign_context_source,
)

__all__ = [
    "get_all_knowledge_sources",
    "get_knowledge_for_role",
    "get_creative_frameworks_source",
    "get_platform_specs_source",
    "get_hook_patterns_source",
    "get_editorial_playbook_source",
    "create_campaign_context_source",
]
