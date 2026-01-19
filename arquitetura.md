# Arquitetura

## Visao Geral

```
┌─────────────────────────────────────────────────────────┐
│                    INTERFACE WEB                         │
│  Dashboard | Projetos | Execucoes | Historico           │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                    CAMADA DE API                         │
│  Auth (Clerk) | Projects | Executions | Webhooks        │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                    ORQUESTRADOR                          │
│  - Carrega contexto (3 camadas)                         │
│  - Executa pipeline de agentes                          │
│  - Gerencia checkpoints humanos                         │
│  - Salva aprendizados                                   │
└─────────────────────────────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│   ANALISTA    │  │   PADROES     │  │   CRIATIVO    │
│               │  │               │  │               │
│ Processar     │  │ Identificar   │  │ Gerar copys   │
│ dados, KPIs   │──│ correlacoes   │──│ e roteiros    │
└───────────────┘  └───────────────┘  └───────────────┘
                           │
                           ▼
                  ┌───────────────┐
                  │  ESTRATEGICO  │
                  │               │
                  │ Consolidar    │
                  │ e priorizar   │
                  └───────────────┘
                           │
                           ▼
                  ┌───────────────┐
                  │  CHECKPOINT   │
                  │   HUMANO      │
                  └───────────────┘
```

## Camadas de Contexto

O sistema usa 3 camadas de contexto para memoria persistente:

### Camada 1: Base de Conhecimento (Nicho)

**Quando:** Setup + atualizacao rara (3-6 meses)
**Conteudo:**
- Pesquisa de nicho
- Mapa de concorrentes
- Benchmarks do setor
- Frameworks de copy
- Linguagem do publico

**Persistencia:** PostgreSQL (tabela `niche_knowledge`)

### Camada 2: Contexto do Cliente

**Quando:** Atualizado a cada execucao
**Conteudo:**
- Historico de campanhas
- Padroes especificos do cliente
- Preferencias de tom/estilo
- Aprendizados (o que funcionou)
- Feedback acumulado

**Persistencia:** PostgreSQL + pgvector (tabela `client_context`)

### Camada 3: Contexto de Execucao

**Quando:** Informado a cada analise
**Conteudo:**
- Dados da campanha atual
- Objetivo da analise
- Instrucoes do operador
- Periodo de foco

**Persistencia:** Memoria da sessao

## Pipeline de Agentes

```
┌─────────────┐
│   INPUT     │
│  (dados +   │
│  contexto)  │
└──────┬──────┘
       │
       ▼
┌─────────────┐     ┌─────────────┐
│  ANALISTA   │────▶│  PADROES    │
│             │     │             │
│ - KPIs      │     │ - O que     │
│ - Ranking   │     │   funciona  │
│ - Anomalias │     │ - Clusters  │
└─────────────┘     └──────┬──────┘
                          │
                          ▼
                   ┌─────────────┐
                   │  CRIATIVO   │
                   │             │
                   │ - Copys     │
                   │ - Roteiros  │
                   │ - Headlines │
                   └──────┬──────┘
                          │
                          ▼
                   ┌─────────────┐
                   │ CHECKPOINT  │ ◀── Operador revisa
                   └──────┬──────┘
                          │
                          ▼
                   ┌─────────────┐
                   │ ESTRATEGICO │
                   │             │
                   │ - Sintese   │
                   │ - Plano     │
                   │ - Projecoes │
                   └──────┬──────┘
                          │
                          ▼
                   ┌─────────────┐
                   │   OUTPUT    │
                   │             │
                   │ - Relatorio │
                   │ - Copys     │
                   │ - Acoes     │
                   └─────────────┘
```

## Multi-tenancy

Cada organizacao (agencia) tem dados isolados:

- Queries sempre filtradas por `organization_id`
- Storage separado por prefixo
- Logs auditaveis por tenant
- Permissoes por role (admin, strategist, operator)

## Checkpoints Humanos

| Checkpoint | Momento | Revisao |
|------------|---------|---------|
| Pos-Pesquisador | Onboarding | Base de conhecimento |
| Pos-Padroes | Analise | Insights identificados |
| Pos-Criativo | Analise | Copys e roteiros |
| Pos-Estrategico | Final | Recomendacoes |

O feedback do checkpoint alimenta a Camada 2 para aprendizado.

---

# Agentes

O sistema possui 5 agentes especializados. Os prompts completos estao em `prompts/`.

## 1. Agente Pesquisador

**Responsabilidade:** Coletar conhecimento sobre o nicho do cliente.

| Aspecto | Detalhe |
|---------|---------|
| Trigger | Onboarding + sob demanda |
| Frequencia | Rara (setup + atualizacoes periodicas) |
| Input | Info do cliente, nicho, concorrentes |
| Output | Mapa competitivo, perfil publico, benchmarks, frameworks |

**Ferramentas:**
- WebSearch (busca)
- WebFetch (scraping)
- Meta Ad Library (anuncios)

---

## 2. Agente Analista

**Responsabilidade:** Processar dados e extrair metricas.

| Aspecto | Detalhe |
|---------|---------|
| Trigger | Upload de dados ou conexao API |
| Frequencia | A cada execucao |
| Input | Dados de campanha (CSV, XLSX, API) |
| Output | KPIs, ranking de criativos, anomalias, evolucao |

**Metricas calculadas:**
- CTR, CPC, CPM
- Custo por visita/conversa
- Evolucao temporal
- Comparativo com benchmark

---

## 3. Agente Padroes

**Responsabilidade:** Identificar o que funciona nos criativos.

| Aspecto | Detalhe |
|---------|---------|
| Trigger | Apos Agente Analista |
| Frequencia | A cada execucao |
| Input | Ranking de criativos + metadados |
| Output | Padroes por dimensao, correlacoes, clusters |

**Dimensoes analisadas:**
- Formato (video, carrossel, reels)
- Visual (cores, enquadramento, presenca humana)
- Copy (tom, estrutura, gatilhos)
- CTA (tipo, posicionamento)
- Timing (dia, horario, sazonalidade)
- Influenciador (presenca, tipo)

---

## 4. Agente Criativo

**Responsabilidade:** Gerar copys e roteiros baseados em padroes.

| Aspecto | Detalhe |
|---------|---------|
| Trigger | Apos Padroes ou sob demanda |
| Frequencia | A cada execucao criativa |
| Input | Padroes + contexto do cliente + briefing |
| Output | Copys, roteiros, headlines, CTAs |

**Frameworks usados:**
- PAS (Problem-Agitation-Solution)
- AIDA (Attention-Interest-Desire-Action)
- BAB (Before-After-Bridge)
- Storytelling

---

## 5. Agente Estrategico

**Responsabilidade:** Consolidar e priorizar recomendacoes.

| Aspecto | Detalhe |
|---------|---------|
| Trigger | Final do pipeline |
| Frequencia | A cada execucao |
| Input | Outputs de todos os agentes |
| Output | Resumo executivo, recomendacoes, plano de acao |

**Entregaveis:**
- Resumo executivo (headline + key findings)
- Recomendacoes priorizadas (impacto x esforco)
- Plano de acao (7d, 30d, 90d)
- Riscos e mitigacoes
- Aprendizados para registro

---

## Comunicacao entre Agentes

```typescript
// Cada agente recebe input tipado e retorna output tipado

interface AnalystOutput {
  kpis: KPI[];
  creativeRanking: Creative[];
  anomalies: Anomaly[];
  timeSeries: TimeSeriesPoint[];
}

interface PatternsOutput {
  patterns: Pattern[];
  crossCorrelations: Correlation[];
  clusters: Cluster[];
}

interface CreativeOutput {
  copys: Copy[];
  scripts: Script[];
  headlines: Headline[];
  ctas: CTA[];
}

interface StrategicOutput {
  executiveSummary: Summary;
  recommendations: Recommendation[];
  actionPlan: ActionPlan;
  risks: Risk[];
  learnings: Learning[];
}
```

## Configuracao de Agentes

Cada agente e configurado em `lib/agents/`:

```typescript
// lib/agents/analyst.ts
import { createAgent } from "@/lib/orchestrator";
import analystPrompt from "@/prompts/analyst.md";

export const analystAgent = createAgent({
  name: "analyst",
  systemPrompt: analystPrompt,
  tools: ["dataParser", "calculator", "chartGenerator"],
  maxTokens: 4096,
  temperature: 0.3, // mais deterministico
});
```
