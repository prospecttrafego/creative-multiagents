"""
Knowledge Base Tool.

Permite que agentes consultem a base de conhecimento interna
com frameworks criativos, specs de plataformas e patterns de hooks.
"""

from pathlib import Path
from typing import Optional
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class KnowledgeQueryInput(BaseModel):
    """Input para consulta da knowledge base."""

    topic: str = Field(
        ...,
        description="Topico a consultar: 'frameworks', 'platforms', 'hooks', ou termo especifico",
    )
    subtopic: Optional[str] = Field(
        default=None,
        description="Subtopico especifico (ex: 'PAS', 'TikTok', 'curiosity_gap')",
    )


class KnowledgeBaseTool(BaseTool):
    """
    Tool para consultar a base de conhecimento interna.

    Contem:
    - Frameworks criativos (PAS, AIDA, BAB, HSO, etc.)
    - Especificacoes de plataformas (TikTok, Instagram, YouTube, etc.)
    - Patterns de ganchos (tipos, quando usar, exemplos)
    """

    name: str = "Knowledge Base Tool"
    description: str = """
    Consulta a base de conhecimento interna do sistema.
    Use para obter informacoes sobre:
    - Frameworks criativos (PAS, AIDA, BAB, HSO, FAB, 4Ps)
    - Especificacoes tecnicas de plataformas (safe zones, duracoes, formatos)
    - Patterns de ganchos (tipos, exemplos, quando usar cada um)

    Topicos disponiveis: 'frameworks', 'platforms', 'hooks'
    """
    args_schema: type[BaseModel] = KnowledgeQueryInput

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._knowledge_dir = (
            Path(__file__).parent.parent / "knowledge"
        )

    def _run(self, topic: str, subtopic: Optional[str] = None) -> str:
        """Consulta a knowledge base."""
        topic_lower = topic.lower()

        # Mapeia topicos para arquivos
        topic_files = {
            "frameworks": "creative_frameworks.md",
            "creative_frameworks": "creative_frameworks.md",
            "pas": "creative_frameworks.md",
            "aida": "creative_frameworks.md",
            "bab": "creative_frameworks.md",
            "hso": "creative_frameworks.md",
            "platforms": "platform_specs.md",
            "platform_specs": "platform_specs.md",
            "tiktok": "platform_specs.md",
            "instagram": "platform_specs.md",
            "youtube": "platform_specs.md",
            "facebook": "platform_specs.md",
            "reels": "platform_specs.md",
            "shorts": "platform_specs.md",
            "hooks": "hook_patterns.md",
            "hook_patterns": "hook_patterns.md",
            "gancho": "hook_patterns.md",
            "ganchos": "hook_patterns.md",
        }

        # Encontra o arquivo correspondente
        filename = topic_files.get(topic_lower)

        if not filename:
            # Se nao encontrou, tenta buscar em todos os arquivos
            return self._search_all_files(topic, subtopic)

        file_path = self._knowledge_dir / filename

        if not file_path.exists():
            return f"Erro: Arquivo de conhecimento '{filename}' nao encontrado."

        content = file_path.read_text(encoding="utf-8")

        # Se tem subtopico, tenta extrair secao especifica
        if subtopic:
            extracted = self._extract_section(content, subtopic)
            if extracted:
                return extracted

        return content

    def _extract_section(self, content: str, section_name: str) -> Optional[str]:
        """Tenta extrair uma secao especifica do conteudo."""
        lines = content.split("\n")
        section_start = None
        section_end = None
        section_level = 0

        section_name_lower = section_name.lower()

        for i, line in enumerate(lines):
            # Detecta headers markdown
            if line.startswith("#"):
                # Conta nivel do header
                level = len(line) - len(line.lstrip("#"))

                # Verifica se e a secao que procuramos
                header_text = line.lstrip("#").strip().lower()
                if section_name_lower in header_text:
                    section_start = i
                    section_level = level
                    continue

                # Se ja encontrou inicio e encontrou header de mesmo nivel ou superior
                if section_start is not None and level <= section_level:
                    section_end = i
                    break

        if section_start is not None:
            if section_end is None:
                section_end = len(lines)
            return "\n".join(lines[section_start:section_end])

        return None

    def _search_all_files(self, query: str, subtopic: Optional[str] = None) -> str:
        """Busca em todos os arquivos da knowledge base."""
        results = []
        query_lower = query.lower()

        for file_path in self._knowledge_dir.glob("*.md"):
            content = file_path.read_text(encoding="utf-8")

            # Verifica se o termo aparece no arquivo
            if query_lower in content.lower():
                # Extrai secao se possivel
                section = self._extract_section(content, query)
                if section:
                    results.append(
                        f"## De {file_path.name}:\n{section}"
                    )
                else:
                    # Retorna contexto em torno da ocorrencia
                    results.append(
                        f"## Encontrado em {file_path.name}\n"
                        "(Termo encontrado, mas secao especifica nao identificada)"
                    )

        if results:
            return "\n\n---\n\n".join(results)

        return (
            f"Nenhum resultado encontrado para '{query}'. "
            "Topicos disponiveis: frameworks, platforms, hooks"
        )
