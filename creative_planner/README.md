# Creative Planner

Sistema Multi-Agente CrewAI para Planejamento de Criativos Publicitarios.

Transforma briefs de campanha em pacotes criativos prontos para producao, simulando uma agencia criativa com 8 agentes especializados que colaboram, debatem e produzem roteiros, storyboards e matrizes de teste.

## Indice

- [Inicio Rapido](#inicio-rapido)
- [Requisitos](#requisitos)
- [Instalacao](#instalacao)
- [Configuracao](#configuracao)
- [Uso](#uso)
- [Arquitetura](#arquitetura)
- [Customizacao](#customizacao)
- [API Reference](#api-reference)
- [Troubleshooting](#troubleshooting)

---

## Inicio Rapido

```bash
# 1. Clonar/acessar o projeto
cd creative_planner

# 2. Criar ambiente virtual com uv
uv venv

# 3. Instalar dependencias
uv pip install -e ".[dev]"

# 4. Ativar ambiente
source .venv/bin/activate

# 5. Configurar variaveis de ambiente
cp .env.example .env
# Editar .env com suas chaves de API

# 6. Executar
creative-planner
```

---

## Requisitos

- **Python**: 3.10, 3.11, 3.12 ou 3.13
- **uv**: Gerenciador de pacotes (recomendado) ou pip
- **API Keys**: OpenAI e/ou Anthropic

### Instalando uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

---

## Instalacao

### Opcao 1: Com uv (Recomendado)

```bash
# Criar ambiente virtual
uv venv

# Instalar projeto em modo editavel
uv pip install -e ".[dev]"

# Ativar ambiente
source .venv/bin/activate  # Linux/macOS
# ou
.venv\Scripts\activate     # Windows
```

### Opcao 2: Com pip

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar
source venv/bin/activate  # Linux/macOS

# Instalar
pip install -e ".[dev]"
```

---

## Configuracao

### 1. Variaveis de Ambiente

Copie o arquivo de exemplo e configure suas chaves:

```bash
cp .env.example .env
```

Edite `.env`:

```env
# OBRIGATORIO: Pelo menos uma chave
OPENAI_API_KEY=sk-sua-chave-openai
ANTHROPIC_API_KEY=sk-ant-sua-chave-anthropic

# OPCIONAL: Configuracoes
DEFAULT_TEMPERATURE=0.7
DEBUG_MODE=false
MAX_RETRIES=3
```

### 2. Configuracao de Modelos (Opcional)

Edite `src/creative_planner/config/llm_config.py` para ajustar qual modelo cada agente usa:

```python
LLM_ROLES = {
    "creative_director": "gpt-4o",           # Manager - modelo robusto
    "trend_hunter": "gpt-4o-mini",           # Pesquisa - modelo economico
    "competitive_analyst": "gpt-4o-mini",
    "data_analyst": "gpt-4o-mini",
    "creative_strategist": "gpt-4o",         # Estrategia - modelo robusto
    "copywriter": "claude-sonnet-4-20250514",# Redacao - Claude e bom em texto
    "visual_storyteller": "gpt-4o",
    "qa_guardian": "gpt-4o-mini",
}
```

### 3. Personalizar Agentes (Opcional)

Edite `src/creative_planner/config/agents.yaml` para ajustar personalidades:

```yaml
copywriter:
  role: "Senior Copywriter Especialista em Video Curto"
  goal: "Criar roteiros que param o scroll e geram conversao"
  backstory: |
    Voce e um copywriter com 10 anos de experiencia em direct response.
    Sua especialidade sao videos curtos para TikTok e Instagram...
```

---

## Uso

### Executar via CLI

```bash
# Usar brief de exemplo embutido
creative-planner

# Ou via modulo Python
python -m creative_planner.main
```

### Usar como Biblioteca

```python
from creative_planner import CreativePipelineFlow, CampaignBrief
from creative_planner.models.inputs import (
    CampaignObjective,
    Platform,
    ProductionBudget,
    ToneOfVoice,
)

# Criar brief
brief = CampaignBrief(
    objective=CampaignObjective.CONVERSION,
    product_name="Meu Produto",
    product_description="Descricao detalhada do produto...",
    target_audience="Publico-alvo especifico...",
    platforms=[Platform.INSTAGRAM_REELS, Platform.TIKTOK],
    production_budget=ProductionBudget.MEDIUM,
    timeline_days=7,
    brand_voice=ToneOfVoice.RELATABLE,
    num_scripts_requested=3,
)

# Executar pipeline
flow = CreativePipelineFlow(brief=brief)
result = flow.kickoff()

# Acessar resultados
print(f"Status: {flow.state.status}")
print(f"Logs: {flow.state.logs}")
```

### Executar Crews Individuais

```python
from creative_planner.crews import ResearchCrew, ScriptwritingCrew

# Executar apenas pesquisa
research = ResearchCrew()
result = research.kickoff({
    "product_name": "FitApp",
    "target_audience": "Mulheres 25-40",
    "platforms": ["instagram_reels", "tiktok"],
})

print(result["trend_report"])
print(result["competitive_report"])
```

---

## Arquitetura

### Pipeline de 8 Fases + 4 Debates

```
┌─────────────────────────────────────────────────────────────┐
│                     CREATIVE PIPELINE                        │
└─────────────────────────────────────────────────────────────┘

    [FASE 1: INTAKE]
          │
          ▼
    [FASE 2: RESEARCH] ─────► 3 agentes em paralelo
          │                   - Trend Hunter
          │                   - Competitive Analyst
          │                   - Data Analyst
          ▼
    [DEBATE 1: DIAGNOSTICO] ─► Creative Director + 3 pesquisadores
          │
          ▼
    [FASE 3: ESTRATEGIA] ────► Creative Strategist
          │
          ▼
    [DEBATE 2: DIRECAO] ─────► CD + Strategist + Copy + Visual
          │
          ▼
    ╔═════════════════╗
    ║  CHECKPOINT 1   ║ ◄──── Aprovacao humana (sugerida)
    ╚════════╤════════╝
             │
             ▼
    [FASE 4: ROTEIROS] ──────► Copywriter
          │
          ▼
    ╔═════════════════╗
    ║  CHECKPOINT 2   ║ ◄──── Aprovacao humana (opcional)
    ╚════════╤════════╝
             │
             ▼
    [FASE 5: STORYBOARD] ────► Visual Storyteller
          │
          ▼
    [FASE 6: MATRIZ TESTES] ─► Creative Strategist
          │
          ▼
    [DEBATE 3: VARIACOES] ───► CD + Strategist + Copy + Data
          │
          ▼
    [FASE 7: QA] ────────────► QA Guardian
          │
          ▼
    [DEBATE 4: REVISAO FINAL] ► TODOS os agentes
          │
          ▼
    ╔═════════════════╗
    ║  CHECKPOINT 3   ║ ◄──── Aprovacao humana (OBRIGATORIO)
    ╚════════╤════════╝
             │
             ▼
    [FASE 8: EMPACOTAMENTO] ─► Creative Director
          │
          ▼
       [SUCESSO]
```

### Os 8 Agentes

| Agente | Papel | Especialidade |
|--------|-------|---------------|
| **Creative Director** | Manager | Coordena debates, toma decisoes finais |
| **Trend Hunter** | Pesquisador | Tendencias de plataforma, formatos em alta |
| **Competitive Analyst** | Pesquisador | Teardown de concorrentes, white spaces |
| **Data Analyst** | Pesquisador | Performance historica, patterns de sucesso |
| **Creative Strategist** | Estrategista | Frameworks, direcoes, specs de roteiro |
| **Copywriter** | Redator | Roteiros, hooks, CTAs, tom de voz |
| **Visual Storyteller** | Art Director | Storyboards, shot lists, visual inicial |
| **QA Guardian** | Revisor | Claims, compliance, riscos de marca |

### Estrutura de Pastas

```
src/creative_planner/
├── config/           # Configuracoes YAML e Python
│   ├── agents.yaml   # Definicao dos 8 agentes
│   ├── tasks.yaml    # Tasks de cada fase
│   ├── settings.py   # Settings Pydantic
│   └── llm_config.py # Mapeamento agente -> modelo
│
├── models/           # Modelos de dados Pydantic
│   ├── inputs.py     # CampaignBrief, enums
│   ├── outputs.py    # Script, Storyboard
│   ├── state.py      # PipelineState
│   └── debate.py     # DebateResult
│
├── knowledge/        # Base de conhecimento
│   ├── sources.py    # Helpers para TextFileKnowledgeSource
│   ├── creative_frameworks.md
│   ├── platform_specs.md
│   ├── hook_patterns.md
│   └── editorial_playbook.md
│
├── tools/            # Ferramentas dos agentes
│   └── mock_tools.py # Mocks para desenvolvimento
│
├── crews/            # Crews do CrewAI
│   ├── research.py   # 3 agentes pesquisando
│   ├── strategy.py   # Definicao estrategica
│   ├── scriptwriting.py
│   ├── storyboard.py
│   ├── testing.py    # Matriz de testes
│   ├── qa.py         # Compliance
│   ├── packaging.py  # Empacotamento final
│   └── debates.py    # 4 crews hierarquicas
│
├── flows/            # Orquestracao
│   └── creative_pipeline.py
│
└── guardrails/       # Validacoes
    └── validators.py
```

---

## Customizacao

### Adicionar Novo Agente

1. **Definir em agents.yaml**:
```yaml
novo_agente:
  role: "Especialista em X"
  goal: "Fazer Y"
  backstory: "Descricao..."
```

2. **Criar tasks em tasks.yaml**:
```yaml
nova_task:
  description: "Executar {variavel}..."
  expected_output: "Relatorio com..."
```

3. **Mapear modelo em llm_config.py**:
```python
LLM_ROLES["novo_agente"] = "gpt-4o-mini"
```

4. **Usar em uma crew**:
```python
config = crew_config.agents_config["novo_agente"]
agent = Agent(
    role=config["role"],
    goal=config["goal"],
    backstory=config["backstory"],
    llm=get_llm_for_role("novo_agente"),
)
```

### Adicionar Nova Tool

```python
# Em tools/minha_tool.py
from crewai.tools import BaseTool

class MinhaFerramenta(BaseTool):
    name: str = "Minha Ferramenta"
    description: str = "Faz algo util..."

    def _run(self, query: str) -> str:
        # Implementar logica
        return resultado

# Usar no agente
agent = Agent(
    role="...",
    tools=[MinhaFerramenta()],
)
```

### Modificar Base de Conhecimento

Edite os arquivos `.md` em `src/creative_planner/knowledge/`:

- `creative_frameworks.md` - Adicione seus frameworks
- `platform_specs.md` - Atualize specs de plataforma
- `hook_patterns.md` - Inclua patterns que funcionam
- `editorial_playbook.md` - Guidelines da sua marca

---

## API Reference

### CampaignBrief

```python
class CampaignBrief(BaseModel):
    # Obrigatorios
    objective: CampaignObjective  # AWARENESS, CONSIDERATION, CONVERSION, RETENTION
    product_name: str
    product_description: str
    target_audience: str
    platforms: List[Platform]     # TIKTOK, INSTAGRAM_REELS, YOUTUBE_SHORTS, FACEBOOK_REELS
    production_budget: ProductionBudget  # LOW, MEDIUM, HIGH
    timeline_days: int

    # Opcionais
    brand_name: Optional[str]
    brand_voice: Optional[ToneOfVoice]  # ASPIRATIONAL, RELATABLE, AUTHORITATIVE, etc
    brand_values: Optional[List[str]]
    approved_claims: Optional[List[str]]
    words_to_use: Optional[List[str]]
    words_to_avoid: Optional[List[str]]
    visual_guidelines: Optional[str]
    competitor_references: Optional[List[str]]
    previous_winners: Optional[str]
    previous_losers: Optional[str]
    num_scripts_requested: int = 3
    max_hook_variations: int = 3
    max_cta_variations: int = 2
    max_duration_seconds: Optional[int]
```

### CreativePipelineFlow

```python
from creative_planner.flows import CreativePipelineFlow

# Criar flow com brief
flow = CreativePipelineFlow(brief=campaign_brief)

# Executar
result = flow.kickoff()

# Acessar estado
flow.state.current_phase      # Fase atual
flow.state.status            # Status (pending, in_progress, completed, failed)
flow.state.trend_report      # Resultado da pesquisa de tendencias
flow.state.scripts           # Lista de scripts criados
flow.state.storyboards       # Lista de storyboards
flow.state.logs              # Historico de logs
flow.state.errors            # Lista de erros
```

### Crews Individuais

```python
from creative_planner.crews import (
    ResearchCrew,
    StrategyCrew,
    ScriptwritingCrew,
    StoryboardCrew,
    TestingMatrixCrew,
    QACrew,
    PackagingCrew,
)

# Cada crew tem kickoff(inputs: dict) -> dict
crew = ResearchCrew()
result = crew.kickoff({
    "product_name": "...",
    "target_audience": "...",
    "platforms": [...],
})
```

---

## Troubleshooting

### Erro: ModuleNotFoundError: No module named 'crewai'

```bash
# Verificar se ambiente esta ativado
which python  # Deve mostrar .venv/bin/python

# Reinstalar
source .venv/bin/activate
uv pip install -e ".[dev]"
```

### Erro: API key not found

```bash
# Verificar .env existe
cat .env

# Verificar variaveis carregadas
python -c "from dotenv import load_dotenv; load_dotenv(); import os; print(os.getenv('OPENAI_API_KEY'))"
```

### Erro: Python version incompatible

```bash
# Verificar versao
python --version  # Deve ser 3.10-3.13

# Atualizar .python-version se necessario
echo "3.13" > .python-version
```

### Erro: File not found no knowledge

Os arquivos `.md` devem estar em:
`src/creative_planner/knowledge/`

Verificar:
```bash
ls src/creative_planner/knowledge/
# Deve mostrar: creative_frameworks.md, hook_patterns.md, platform_specs.md, editorial_playbook.md
```

### Pipeline travado em checkpoint

Os checkpoints esperam aprovacao humana. Em desenvolvimento, o sistema auto-aprova. Para producao, implementar webhook/callback em `_should_auto_approve()`.

---

## Testes

```bash
# Rodar todos os testes
pytest tests/ -v

# Rodar com cobertura
pytest tests/ --cov=creative_planner

# Rodar teste especifico
pytest tests/test_basic.py -v
```

---

## Contribuindo

1. Fork o repositorio
2. Crie branch para feature (`git checkout -b feature/nova-feature`)
3. Commit suas mudancas (`git commit -m 'Add nova feature'`)
4. Push para branch (`git push origin feature/nova-feature`)
5. Abra Pull Request

---

## Licenca

MIT License - veja [LICENSE](LICENSE) para detalhes.

---

## Links Uteis

- [Documentacao CrewAI](https://docs.crewai.com)
- [OpenAI API](https://platform.openai.com/docs)
- [Anthropic API](https://docs.anthropic.com)
