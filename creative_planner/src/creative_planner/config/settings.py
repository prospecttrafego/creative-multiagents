"""
Configuracoes globais do Creative Planner.

Carrega variaveis de ambiente e define valores padrao.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Carregar .env
load_dotenv()


class Settings(BaseSettings):
    """Configuracoes da aplicacao."""

    # ==========================================================================
    # LLM API Keys
    # ==========================================================================
    OPENAI_API_KEY: str = Field(default="", description="OpenAI API Key")
    ANTHROPIC_API_KEY: str = Field(default="", description="Anthropic API Key")

    # ==========================================================================
    # LLM Models (Estrategia Hibrida)
    # ==========================================================================
    # Manager: precisa de forte raciocinio para coordenar debates
    MANAGER_LLM_MODEL: str = Field(default="gpt-4o", description="LLM para Manager Agent")
    MANAGER_TEMPERATURE: float = Field(default=0.1, description="Temperature para Manager")

    # Workers Criativos: Copywriter, Visual Storyteller
    WORKER_CREATIVE_LLM_MODEL: str = Field(
        default="claude-3-5-sonnet-20241022", description="LLM para agentes criativos"
    )
    CREATIVE_TEMPERATURE: float = Field(default=0.7, description="Temperature para criativos")

    # Workers Analiticos: Data Analyst, Competitive Analyst, QA Guardian
    WORKER_ANALYTICAL_LLM_MODEL: str = Field(
        default="gpt-4o-mini", description="LLM para agentes analiticos"
    )
    ANALYTICAL_TEMPERATURE: float = Field(default=0.3, description="Temperature para analiticos")

    # Workers Estrategicos: Creative Strategist, Trend Hunter
    WORKER_STRATEGIC_LLM_MODEL: str = Field(
        default="gpt-4o", description="LLM para agentes estrategicos"
    )
    STRATEGIC_TEMPERATURE: float = Field(default=0.5, description="Temperature para estrategicos")

    # ==========================================================================
    # Tool API Keys (para quando substituir mocks)
    # ==========================================================================
    SERPER_API_KEY: Optional[str] = Field(default=None, description="Serper API Key")
    FIRECRAWL_API_KEY: Optional[str] = Field(default=None, description="Firecrawl API Key")
    GOOGLE_TRENDS_API_KEY: Optional[str] = Field(default=None, description="Google Trends API Key")

    # ==========================================================================
    # CrewAI Configuration
    # ==========================================================================
    CREWAI_STORAGE_DIR: Path = Field(
        default=Path("./data/crewai_storage"), description="Diretorio de storage do CrewAI"
    )
    CREWAI_MEMORY_ENABLED: bool = Field(default=True, description="Habilitar memoria do CrewAI")

    # ==========================================================================
    # Application Settings
    # ==========================================================================
    LOG_LEVEL: str = Field(default="INFO", description="Nivel de log")
    VERBOSE: bool = Field(default=True, description="Modo verbose")
    DEBUG: bool = Field(default=False, description="Modo debug")

    # ==========================================================================
    # Output Directories
    # ==========================================================================
    OUTPUT_DIR: Path = Field(default=Path("./outputs"), description="Diretorio de outputs")
    SCRIPTS_DIR: Path = Field(
        default=Path("./outputs/scripts"), description="Diretorio de scripts"
    )
    STORYBOARDS_DIR: Path = Field(
        default=Path("./outputs/storyboards"), description="Diretorio de storyboards"
    )
    REPORTS_DIR: Path = Field(
        default=Path("./outputs/reports"), description="Diretorio de reports"
    )

    # ==========================================================================
    # Guardrails Configuration
    # ==========================================================================
    MAX_HOOK_VARIATIONS: int = Field(default=3, description="Maximo de variacoes de gancho")
    MAX_CTA_VARIATIONS: int = Field(default=3, description="Maximo de variacoes de CTA")
    MAX_VISUAL_INITIAL_VARIATIONS: int = Field(
        default=2, description="Maximo de variacoes de visual inicial"
    )
    MIN_SCRIPT_WORDS: int = Field(default=50, description="Minimo de palavras por script")
    MAX_SCRIPT_WORDS: int = Field(default=500, description="Maximo de palavras por script")

    # ==========================================================================
    # Agent Configuration
    # ==========================================================================
    MAX_ITER: int = Field(default=25, description="Maximo de iteracoes por agente")
    MAX_EXECUTION_TIME: int = Field(
        default=600, description="Tempo maximo de execucao em segundos"
    )
    MAX_REASONING_ATTEMPTS: int = Field(
        default=3, description="Tentativas de reasoning para agentes"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

    def ensure_directories(self) -> None:
        """Cria diretorios de output se nao existirem."""
        for dir_path in [
            self.OUTPUT_DIR,
            self.SCRIPTS_DIR,
            self.STORYBOARDS_DIR,
            self.REPORTS_DIR,
            self.CREWAI_STORAGE_DIR,
        ]:
            dir_path.mkdir(parents=True, exist_ok=True)


# Singleton
settings = Settings()
