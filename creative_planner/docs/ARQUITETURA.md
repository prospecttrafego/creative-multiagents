# Arquitetura do Creative Planner

## Visao Geral

O Creative Planner e um sistema multi-agente construido com CrewAI que simula uma agencia criativa de alta performance. Transforma briefs de campanha em pacotes criativos prontos para producao atraves de 8 agentes especializados que colaboram, debatem e produzem outputs estruturados.

### Principios Fundamentais

1. **Criativo como Experimento**: Cada roteiro e uma hipotese testavel com KPIs definidos
2. **Tensao Criativa Produtiva**: Debates entre agentes geram solucoes superiores
3. **Constraints como Combustivel**: Specs de plataforma informam, nao limitam

---

## Estrutura do Projeto

```
creative_planner/
├── pyproject.toml              # Configuracao do projeto (uv/hatchling)
├── .python-version             # Versao Python: 3.13
├── .env.example                # Template de variaveis de ambiente
├── CLAUDE.md                   # Documentacao tecnica rapida
├── README.md                   # Guia de implementacao completo
│
├── docs/
│   ├── ARQUITETURA.md          # Este documento
│   └── ANALISE_CONSISTENCIA.md # Analise de alinhamento com spec
│
├── src/creative_planner/
│   ├── __init__.py             # Exports principais
│   ├── main.py                 # Entry point CLI
│   │
│   ├── config/                 # CONFIGURACOES
│   │   ├── __init__.py
│   │   ├── agents.yaml         # Definicao dos 8 agentes
│   │   ├── tasks.yaml          # Definicao das tasks
│   │   ├── settings.py         # Settings com Pydantic
│   │   └── llm_config.py       # Mapeamento agente -> modelo LLM
│   │
│   ├── models/                 # MODELOS DE DADOS
│   │   ├── __init__.py
│   │   ├── inputs.py           # CampaignBrief e enums
│   │   ├── outputs.py          # Script, Storyboard, TestingMatrix
│   │   ├── state.py            # PipelineState
│   │   └── debate.py           # DebateResult, DissentingOpinion
│   │
│   ├── knowledge/              # BASE DE CONHECIMENTO
│   │   ├── __init__.py         # Exports de sources
│   │   ├── sources.py          # TextFileKnowledgeSource helpers
│   │   ├── creative_frameworks.md
│   │   ├── platform_specs.md
│   │   ├── hook_patterns.md
│   │   └── editorial_playbook.md
│   │
│   ├── tools/                  # FERRAMENTAS
│   │   ├── __init__.py
│   │   ├── mock_tools.py       # TrendResearchTool, etc (mocks)
│   │   └── knowledge_tool.py   # KnowledgeBaseTool (legado)
│   │
│   ├── crews/                  # CREWS
│   │   ├── __init__.py
│   │   ├── base.py             # CrewConfig helper
│   │   ├── research.py         # ResearchCrew (Fase 2)
│   │   ├── strategy.py         # StrategyCrew (Fase 3)
│   │   ├── scriptwriting.py    # ScriptwritingCrew (Fase 4)
│   │   ├── storyboard.py       # StoryboardCrew (Fase 5)
│   │   ├── testing.py          # TestingMatrixCrew (Fase 6)
│   │   ├── qa.py               # QACrew (Fase 7)
│   │   ├── packaging.py        # PackagingCrew (Fase 8)
│   │   └── debates.py          # 4 Crews de debate hierarquico
│   │
│   ├── flows/                  # ORQUESTRACAO
│   │   ├── __init__.py
│   │   └── creative_pipeline.py # CreativePipelineFlow principal
│   │
│   └── guardrails/             # VALIDACOES
│       ├── __init__.py
│       └── validators.py       # validate_brief, validate_hypothesis
│
└── tests/                      # TESTES
    └── test_basic.py
```

---

## Os 8 Agentes

### 1. Creative Director (Manager)

**Role**: Diretor Criativo Senior
**Funcao Principal**: Coordenar debates, sintetizar perspectivas, tomar decisoes finais

```yaml
# Em agents.yaml
creative_director:
  role: "Creative Director Senior"
  goal: "Coordenar equipe e garantir excelencia criativa"
  backstory: "Veterano de 15 anos em agencias..."
```

**Participa de**: Todos os 4 debates como `manager_agent`

### 2. Trend Hunter

**Role**: Cacador de Tendencias
**Funcao Principal**: Identificar o que esta funcionando nas plataformas

**Tools**: `TrendResearchTool`
**Participa de**: Fase 2 (Research), Debate 1 (Diagnostico)

### 3. Competitive Analyst

**Role**: Analista de Inteligencia Competitiva
**Funcao Principal**: Teardown de concorrentes, identificar white spaces

**Tools**: `CompetitiveIntelTool`
**Participa de**: Fase 2 (Research), Debate 1 (Diagnostico)

### 4. Data Analyst

**Role**: Analista de Performance
**Funcao Principal**: Analisar historico de performance, identificar patterns

**Tools**: `PerformanceDataTool`
**Participa de**: Fase 2 (Research), Debates 1 e 3

### 5. Creative Strategist

**Role**: Estrategista Criativo
**Funcao Principal**: Definir frameworks, direcoes estrategicas, Creative Specs

**Participa de**: Fases 3 e 6, Debates 2 e 3

### 6. Copywriter

**Role**: Redator Senior
**Funcao Principal**: Criar roteiros, hooks, CTAs

**Participa de**: Fase 4, Debates 2 e 3

### 7. Visual Storyteller

**Role**: Art Director / Diretor Visual
**Funcao Principal**: Criar storyboards, shot lists, planejamento visual

**Participa de**: Fase 5, Debate 2

### 8. QA Guardian

**Role**: Guardiao de Qualidade e Compliance
**Funcao Principal**: Revisar claims, compliance, riscos de marca

**Participa de**: Fase 7, Debate 4

---

## Pipeline de Execucao

### Fluxo Completo: 8 Fases + 4 Debates + 3 Checkpoints

```
┌─────────────────────────────────────────────────────────────────────┐
│                        CREATIVE PIPELINE                             │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────────┐
│   FASE 1:        │
│   INTAKE         │ ◄─── CampaignBrief do usuario
│   (start)        │      Define escopo do projeto
└────────┬─────────┘
         │
         ▼
┌──────────────────┐     ┌─────────────────────────────────────┐
│   FASE 2:        │     │  3 agentes trabalham em paralelo:   │
│   RESEARCH       │────►│  - Trend Hunter → trend_report      │
│                  │     │  - Competitive → competitive_report │
└────────┬─────────┘     │  - Data Analyst → performance_report│
         │               └─────────────────────────────────────┘
         ▼
┌──────────────────┐     ┌─────────────────────────────────────┐
│   DEBATE 1:      │     │  Crew Hierarquica:                  │
│   DIAGNOSTICO    │────►│  Manager: Creative Director         │
│   (hierarquico)  │     │  Agents: Trend + Competitive + Data │
└────────┬─────────┘     │  Output: diagnostic_synthesis       │
         │               └─────────────────────────────────────┘
         ▼
┌──────────────────┐
│   FASE 3:        │
│   ESTRATEGIA     │────► Creative Strategist define direcoes
│                  │      e Creative Specs
└────────┬─────────┘
         │
         ▼
┌──────────────────┐     ┌─────────────────────────────────────┐
│   DEBATE 2:      │     │  Crew Hierarquica:                  │
│   DIRECAO        │────►│  Manager: Creative Director         │
│   ESTRATEGICA    │     │  Agents: Strategist + Copy + Visual │
└────────┬─────────┘     └─────────────────────────────────────┘
         │
         ▼
╔══════════════════╗
║   CHECKPOINT 1   ║ ◄─── Aprovacao humana (SUGERIDA)
║   (router)       ║      Valida direcao antes de executar
╚════════╤═════════╝
         │
    ┌────┴────┐
    │         │
 approved  revision
    │         │
    ▼         ▼
┌──────────────────┐    ┌──────────────────┐
│   FASE 4:        │    │   AGUARDA        │
│   SCRIPTWRITING  │    │   REVISAO        │
│                  │    │                  │
└────────┬─────────┘    └──────────────────┘
         │
         ▼
╔══════════════════╗
║   CHECKPOINT 2   ║ ◄─── Aprovacao humana (OPCIONAL)
║   (router)       ║      Revisa roteiros antes de storyboard
╚════════╤═════════╝
         │
         ▼
┌──────────────────┐
│   FASE 5:        │
│   STORYBOARD     │────► Visual Storyteller cria storyboards
│                  │      para cada roteiro aprovado
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   FASE 6:        │
│   TESTING MATRIX │────► Creative Strategist define matriz
│                  │      de testes com hipoteses
└────────┬─────────┘
         │
         ▼
┌──────────────────┐     ┌─────────────────────────────────────┐
│   DEBATE 3:      │     │  Crew Hierarquica:                  │
│   VARIACOES      │────►│  Manager: Creative Director         │
│                  │     │  Agents: Strategist + Copy + Data   │
└────────┬─────────┘     └─────────────────────────────────────┘
         │
         ▼
┌──────────────────┐
│   FASE 7:        │
│   QA & COMPLIANCE│────► QA Guardian revisa todo material
│                  │      Claims, riscos, compliance
└────────┬─────────┘
         │
         ▼
┌──────────────────┐     ┌─────────────────────────────────────┐
│   DEBATE 4:      │     │  Crew Hierarquica com TODOS:        │
│   REVISAO FINAL  │────►│  Manager: Creative Director         │
│                  │     │  7 agentes debatendo                │
└────────┬─────────┘     └─────────────────────────────────────┘
         │
         ▼
╔══════════════════╗
║   CHECKPOINT 3   ║ ◄─── Aprovacao humana (OBRIGATORIA)
║   (router)       ║      Decisao final antes de producao
╚════════╤═════════╝
         │
         ▼
┌──────────────────┐
│   FASE 8:        │
│   PACKAGING      │────► Creative Director empacota tudo
│                  │      Sumario executivo + deliverables
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│     SUCESSO      │
│   Pipeline Done  │
└──────────────────┘
```

---

## Crews do Sistema

### Crews de Fase (Sequential)

| Crew | Fase | Agentes | Output |
|------|------|---------|--------|
| ResearchCrew | 2 | Trend + Competitive + Data | 3 reports |
| StrategyCrew | 3 | Creative Strategist | directions + specs |
| ScriptwritingCrew | 4 | Copywriter | scripts + variations |
| StoryboardCrew | 5 | Visual Storyteller | storyboards |
| TestingMatrixCrew | 6 | Creative Strategist | testing matrix |
| QACrew | 7 | QA Guardian | qa_report |
| PackagingCrew | 8 | Creative Director | final package |

### Crews de Debate (Hierarchical)

| Crew | Debate | Manager | Participants |
|------|--------|---------|--------------|
| DiagnosticDebateCrew | 1 | Creative Director | Trend, Competitive, Data |
| StrategyDebateCrew | 2 | Creative Director | Strategist, Copy, Visual |
| VariationsDebateCrew | 3 | Creative Director | Strategist, Copy, Data |
| FinalReviewDebateCrew | 4 | Creative Director | TODOS os 7 agentes |

---

## Sistema de Knowledge

### Fontes Nativas (TextFileKnowledgeSource)

O sistema usa o mecanismo nativo de knowledge do CrewAI:

```python
from creative_planner.knowledge import get_all_knowledge_sources

# Em qualquer crew
crew = Crew(
    agents=[...],
    tasks=[...],
    knowledge_sources=get_all_knowledge_sources(),
    process=Process.sequential,
)
```

### Arquivos de Conhecimento

| Arquivo | Conteudo |
|---------|----------|
| `creative_frameworks.md` | PAS, AIDA, BAB, HSO, FAB, 4Ps |
| `platform_specs.md` | TikTok, Instagram Reels, YouTube Shorts |
| `hook_patterns.md` | 10+ tipos de ganchos com exemplos |
| `editorial_playbook.md` | Tom de voz, claims, guidelines |

### Funcoes Helper

```python
from creative_planner.knowledge import (
    get_all_knowledge_sources,      # Todas as 4 fontes
    get_knowledge_for_role,         # Fontes relevantes por role
    get_creative_frameworks_source, # Fonte especifica
    create_campaign_context_source, # Contexto dinamico (StringKnowledgeSource)
)

# Exemplo: conhecimento especifico por role
sources = get_knowledge_for_role("copywriter")
# Retorna: frameworks, hook_patterns, editorial_playbook

# Exemplo: contexto dinamico de campanha
context = create_campaign_context_source(
    brand_guidelines="...",
    previous_winners="...",
)
```

---

## Modelos de Dados

### Input: CampaignBrief

```python
class CampaignBrief(BaseModel):
    # Obrigatorios
    objective: CampaignObjective  # AWARENESS, CONSIDERATION, CONVERSION, RETENTION
    product_name: str
    product_description: str
    target_audience: str
    platforms: List[Platform]
    production_budget: ProductionBudget  # LOW, MEDIUM, HIGH
    timeline_days: int

    # Contexto de Marca
    brand_name: Optional[str]
    brand_voice: Optional[ToneOfVoice]
    brand_values: Optional[List[str]]

    # Guidelines
    approved_claims: Optional[List[str]]
    words_to_use: Optional[List[str]]
    words_to_avoid: Optional[List[str]]
    visual_guidelines: Optional[str]

    # Historico
    competitor_references: Optional[List[str]]
    previous_winners: Optional[str]
    previous_losers: Optional[str]

    # Escopo
    num_scripts_requested: int = 3
    max_hook_variations: int = 3
    max_cta_variations: int = 2
    max_duration_seconds: Optional[int]
```

### State: PipelineState

```python
class PipelineState(BaseModel):
    # Tracking
    current_phase: str = "intake"
    status: PhaseStatus = PhaseStatus.PENDING

    # Input
    brief: Optional[CampaignBrief]
    scope: Optional[ProjectScope]

    # Fase 2: Research
    trend_report: Optional[str]
    competitive_report: Optional[str]
    performance_report: Optional[str]

    # Debates
    diagnostic_synthesis: Optional[str]
    strategy_debate_result: Optional[str]
    variations_debate_result: Optional[str]
    final_review_result: Optional[str]

    # Outputs
    strategic_directions: List[dict]
    creative_specs: List[CreativeSpec]
    scripts: List[Script]
    hook_variations: List[HookVariation]
    cta_variations: List[CTAVariation]
    storyboards: List[Storyboard]
    testing_matrix: Optional[TestingMatrix]

    # Checkpoints
    checkpoint1_approved: bool = False
    checkpoint2_approved: bool = False
    checkpoint2_skipped: bool = False
    checkpoint3_approved: bool = False
    production_ready: bool = False

    # Logs
    logs: List[str]
    errors: List[dict]
```

### Output: Script

```python
class Script(BaseModel):
    id: str
    title: str
    hook: str
    body: str
    cta: str
    duration_seconds: int
    platform: Platform
    creative_spec: CreativeSpec
    hypothesis: str
    primary_kpi: str
```

### Output: Storyboard

```python
class Storyboard(BaseModel):
    script_id: str
    total_duration: int
    platform: Platform
    beats: List[StoryboardBeat]
    shot_list: List[str]
    b_roll_suggestions: List[str]
    visual_initial_options: List[str]
    safe_zones_check: Dict[str, str]
```

---

## Configuracao de LLMs

### Mapeamento por Role

```python
# Em llm_config.py
LLM_ROLES = {
    "creative_director": "gpt-4o",           # Decisoes criticas
    "trend_hunter": "gpt-4o-mini",           # Pesquisa
    "competitive_analyst": "gpt-4o-mini",    # Analise
    "data_analyst": "gpt-4o-mini",           # Dados
    "creative_strategist": "gpt-4o",         # Estrategia
    "copywriter": "claude-sonnet-4-20250514", # Redacao criativa
    "visual_storyteller": "gpt-4o",          # Visual
    "qa_guardian": "gpt-4o-mini",            # Compliance
}

def get_llm_for_role(role: str) -> LLM:
    model = LLM_ROLES.get(role, "gpt-4o-mini")
    return LLM(model=model)
```

### Filosofia de Alocacao

- **Tarefas criticas** (Director, Strategist, Visual): Modelos mais robustos
- **Tarefas de pesquisa** (Trend, Competitive, Data): Modelos economicos
- **Redacao criativa** (Copywriter): Claude (bom em texto)
- **Compliance** (QA): Modelo economico mas preciso

---

## Guardrails

### Validacoes Implementadas

```python
# Em guardrails/validators.py

def validate_brief(brief: CampaignBrief) -> GuardrailResult:
    """Valida campos obrigatorios e consistencia do brief."""

def validate_hypothesis(hypothesis: str) -> GuardrailResult:
    """Verifica se hipotese tem: variavel, racional, metrica."""

def validate_script_structure(script: str, platform: str) -> GuardrailResult:
    """Verifica hook, corpo, CTA e duracao."""

def validate_brand_compliance(content: str, guidelines: dict) -> GuardrailResult:
    """Checa palavras proibidas e claims."""
```

### Limites do Sistema

- Max 3 variacoes de gancho por roteiro
- Max 3 variacoes de CTA por roteiro
- Max 2 variacoes de visual inicial
- 6-12 combinacoes testaveis por campanha

---

## Tecnologias

### Dependencias Principais

```toml
[project.dependencies]
crewai[tools] = ">=0.86.0"    # Framework multi-agente
pydantic = ">=2.0.0"          # Validacao de dados
openai = ">=1.0.0"            # API OpenAI
anthropic = ">=0.18.0"        # API Anthropic
python-dotenv = ">=1.0.0"     # Variaveis de ambiente
pyyaml = ">=6.0.0"            # Configs YAML
rich = ">=13.0.0"             # Interface CLI
```

### Build System

- **Package Manager**: uv (recomendado) ou pip
- **Build Backend**: hatchling
- **Python**: 3.10-3.13

---

## Extensibilidade

### Adicionar Novo Agente

1. Definir em `config/agents.yaml`
2. Criar tasks em `config/tasks.yaml`
3. Mapear LLM em `config/llm_config.py`
4. Usar em crew existente ou nova

### Adicionar Nova Tool

1. Criar classe em `tools/` herdando `BaseTool`
2. Implementar `_run()` method
3. Associar ao agente

### Adicionar Novo Conhecimento

1. Criar arquivo `.md` em `knowledge/`
2. Adicionar funcao getter em `sources.py`
3. Incluir em `get_all_knowledge_sources()`

### Modificar Flow

1. Editar `flows/creative_pipeline.py`
2. Usar decorators `@start()`, `@listen()`, `@router()`
3. Retornar evento para proximo passo

---

## Proximos Passos Recomendados

1. **Conectar APIs reais** nas tools (Google Trends, TikTok Creative Center)
2. **Implementar webhooks** para checkpoints humanos
3. **Adicionar persistencia** de state (Redis/PostgreSQL)
4. **Criar API REST** para integracao externa
5. **Dashboards** de monitoramento de execucao
