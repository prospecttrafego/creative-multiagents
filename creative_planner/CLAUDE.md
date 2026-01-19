# Creative Planner - Documentacao Tecnica

Sistema Multi-Agente CrewAI para transformar briefs de campanha em pacotes criativos prontos para producao.

## Comandos Rapidos

```bash
# Instalacao
cd creative_planner
uv venv
uv pip install -e ".[dev]"
source .venv/bin/activate

# Executar o sistema
creative-planner

# Ou via Python
PYTHONPATH="$PWD/src:$PYTHONPATH" python -m creative_planner.main

# Rodar testes
pytest tests/ -v

# Verificar tipos
mypy src/creative_planner

# Lint
ruff check src/
ruff format src/
```

## Variaveis de Ambiente

Copie `.env.example` para `.env` e configure:

```bash
cp .env.example .env
```

Variaveis necessarias:
- `OPENAI_API_KEY` - Chave da API OpenAI
- `ANTHROPIC_API_KEY` - Chave da API Anthropic (opcional)

## Arquitetura do Sistema

### Estrutura de Diretorio

```
creative_planner/
├── pyproject.toml              # Configuracao do projeto (uv/pip)
├── .python-version             # Versao Python (3.13)
├── .env.example                # Template de variaveis
├── CLAUDE.md                   # Este arquivo
├── README.md                   # Guia de implementacao
│
├── docs/
│   ├── ARQUITETURA.md          # Documentacao detalhada
│   └── ANALISE_CONSISTENCIA.md # Analise de alinhamento
│
├── src/creative_planner/
│   ├── __init__.py
│   ├── main.py                 # Entry point CLI
│   │
│   ├── config/                 # Configuracoes
│   │   ├── agents.yaml         # Definicao dos 8 agentes
│   │   ├── tasks.yaml          # Definicao das tasks
│   │   ├── settings.py         # Settings Pydantic
│   │   └── llm_config.py       # Mapeamento agente -> modelo
│   │
│   ├── models/                 # Modelos Pydantic
│   │   ├── inputs.py           # CampaignBrief, enums
│   │   ├── outputs.py          # Script, Storyboard, etc
│   │   ├── state.py            # PipelineState
│   │   └── debate.py           # DebateResult
│   │
│   ├── knowledge/              # Base de conhecimento
│   │   ├── sources.py          # TextFileKnowledgeSource helpers
│   │   ├── creative_frameworks.md
│   │   ├── platform_specs.md
│   │   ├── hook_patterns.md
│   │   └── editorial_playbook.md
│   │
│   ├── tools/                  # Tools para agentes
│   │   ├── mock_tools.py       # TrendResearchTool, etc (mocks)
│   │   └── knowledge_tool.py   # KnowledgeBaseTool (legado)
│   │
│   ├── crews/                  # Crews CrewAI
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
│   ├── flows/                  # Flows CrewAI
│   │   └── creative_pipeline.py # CreativePipelineFlow
│   │
│   └── guardrails/             # Validacoes
│       └── validators.py       # validate_brief, etc
│
└── tests/                      # Testes pytest
```

### Pipeline de 8 Fases + 4 Debates

```
FASE 1: Intake        → Recebe brief, define escopo
    ↓
FASE 2: Research      → 3 agentes em paralelo (trends, competitive, data)
    ↓
DEBATE 1: Diagnostico → Trend + Competitive + Data + Creative Director (manager)
    ↓
FASE 3: Strategy      → Creative Strategist define direcoes
    ↓
DEBATE 2: Estrategia  → Strategist + Copywriter + Visual + Creative Director
    ↓
CHECKPOINT 1          → Aprovacao humana (sugerida)
    ↓
FASE 4: Scriptwriting → Copywriter cria roteiros + variacoes
    ↓
CHECKPOINT 2          → Aprovacao humana (opcional)
    ↓
FASE 5: Storyboard    → Visual Storyteller cria storyboards
    ↓
FASE 6: Testing Matrix → Strategist define matriz de testes
    ↓
DEBATE 3: Variacoes   → Strategist + Copywriter + Data + Creative Director
    ↓
FASE 7: QA            → QA Guardian revisa compliance
    ↓
DEBATE 4: Final Review → TODOS + QA Guardian + Creative Director
    ↓
CHECKPOINT 3          → Aprovacao humana (OBRIGATORIO)
    ↓
FASE 8: Packaging     → Creative Director empacota outputs
```

### Os 8 Agentes

| Agente | Role | Fase Principal |
|--------|------|----------------|
| Creative Director | Manager/Coordenador | Debates (manager) |
| Trend Hunter | Pesquisa de tendencias | Fase 2, Debate 1 |
| Competitive Analyst | Analise competitiva | Fase 2, Debate 1 |
| Data Analyst | Performance historica | Fase 2, Debates 1,3 |
| Creative Strategist | Estrategia criativa | Fases 3,6, Debates 2,3 |
| Copywriter | Redacao de roteiros | Fase 4, Debates 2,3 |
| Visual Storyteller | Storyboards e visual | Fase 5, Debate 2 |
| QA Guardian | Compliance e revisao | Fase 7, Debate 4 |

### Knowledge Sources (Nativo CrewAI)

O sistema usa `TextFileKnowledgeSource` nativo do CrewAI:

```python
from creative_planner.knowledge import get_all_knowledge_sources

# Usar em uma Crew
crew = Crew(
    agents=[...],
    tasks=[...],
    knowledge_sources=get_all_knowledge_sources(),  # 4 sources
)
```

Fontes disponiveis:
- `creative_frameworks.md` - PAS, AIDA, BAB, HSO, FAB, 4Ps
- `platform_specs.md` - TikTok, Instagram Reels, YouTube Shorts
- `hook_patterns.md` - Tipos de ganchos com exemplos
- `editorial_playbook.md` - Tom de voz, palavras, claims

### Crews Hierarquicas (Debates)

Os 4 debates usam `Process.hierarchical` com Creative Director como manager:

```python
# Em debates.py
crew = Crew(
    agents=[agent1, agent2, agent3],
    tasks=[debate_task],
    manager_agent=creative_director,
    process=Process.hierarchical,
    knowledge_sources=get_all_knowledge_sources(),
)
```

## Arquivos de Configuracao

### agents.yaml

Define os 8 agentes com role, goal e backstory.

### tasks.yaml

Define as tasks com description e expected_output.
Usa variaveis como `{product_name}`, `{target_audience}`.

### llm_config.py

Mapeia agentes para modelos:

```python
LLM_ROLES = {
    "creative_director": "gpt-4o",
    "copywriter": "claude-sonnet-4-20250514",
    "data_analyst": "gpt-4o-mini",
    # ...
}
```

## Modelos de Dados

### CampaignBrief (input)

```python
brief = CampaignBrief(
    objective=CampaignObjective.CONVERSION,
    product_name="FitApp Pro",
    target_audience="Mulheres 25-40...",
    platforms=[Platform.INSTAGRAM_REELS, Platform.TIKTOK],
    production_budget=ProductionBudget.MEDIUM,
    timeline_days=7,
    # ...
)
```

### PipelineState

Armazena todo o estado durante execucao:
- Brief e scope
- Resultados de cada fase
- Logs e erros
- Checkpoints aprovados

## Como Adicionar/Modificar

### Novo Agente

1. Adicionar em `config/agents.yaml`
2. Criar tasks em `config/tasks.yaml`
3. Adicionar ao LLM_ROLES em `llm_config.py`
4. Usar em uma crew existente ou nova

### Nova Tool

1. Criar classe em `tools/` herdando de `BaseTool`
2. Implementar `_run()` method
3. Adicionar ao agente relevante

### Nova Crew

1. Criar arquivo em `crews/`
2. Seguir padrao das existentes
3. Adicionar ao `__init__.py`
4. Integrar no flow

### Novo Passo no Flow

1. Editar `flows/creative_pipeline.py`
2. Criar metodo com decorator `@listen("evento_anterior")`
3. Retornar evento para proximo passo

## Dependencias Principais

```toml
crewai[tools]>=0.86.0    # Framework multi-agente
pydantic>=2.0.0          # Validacao de dados
openai>=1.0.0            # API OpenAI
anthropic>=0.18.0        # API Anthropic
python-dotenv>=1.0.0     # Variaveis de ambiente
pyyaml>=6.0.0            # Configs YAML
rich>=13.0.0             # Interface terminal
```

## Troubleshooting

### Erro: "No module named 'crewai'"
```bash
source .venv/bin/activate
uv pip install -e ".[dev]"
```

### Erro: "File not found" no knowledge
Os arquivos .md devem estar em `src/creative_planner/knowledge/`

### Erro: "API key not found"
Verificar `.env` com as chaves corretas

### Erro: "Python version"
Usar Python 3.10-3.13. Verificar `.python-version`
