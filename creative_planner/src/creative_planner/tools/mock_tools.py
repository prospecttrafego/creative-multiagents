"""
Mock Tools para Desenvolvimento.

Estas tools retornam dados simulados para permitir desenvolvimento
e teste do sistema sem depender de APIs externas.

Em producao, substituir por tools reais que consultam:
- TikTok Creative Center API
- Meta Ad Library API
- Google Trends API
- Ferramentas de analytics internas
"""

from typing import Any
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class TrendSearchInput(BaseModel):
    """Input para busca de tendencias."""

    category: str = Field(..., description="Categoria do produto/servico")
    platform: str = Field(
        default="all", description="Plataforma especifica (tiktok, instagram, youtube)"
    )
    region: str = Field(default="BR", description="Regiao/pais")


class TrendResearchTool(BaseTool):
    """
    Tool para pesquisa de tendencias de conteudo.

    Em producao, consulta TikTok Creative Center, Google Trends, etc.
    Versao mock retorna dados simulados.
    """

    name: str = "Trend Research Tool"
    description: str = """
    Pesquisa tendencias atuais de conteudo em plataformas de video curto.
    Use para descobrir:
    - Formatos de video em alta
    - Sons e musicas trending
    - Estilos visuais populares
    - Temas e nichos em crescimento
    - Hashtags relevantes
    """
    args_schema: type[BaseModel] = TrendSearchInput

    def _run(self, category: str, platform: str = "all", region: str = "BR") -> str:
        """Retorna dados mock de tendencias."""
        return f"""
## Relatorio de Tendencias - {category}
**Plataforma:** {platform} | **Regiao:** {region}

### Formatos em Alta
1. **POV Videos** - Engajamento 2.3x acima da media
   - Videos em primeira pessoa contando experiencias
   - Funciona bem para: transformacao, dia-a-dia, humor

2. **Get Ready With Me (GRWM)** - Crescimento de 45% no ultimo mes
   - Formato conversacional enquanto se arruma
   - Alta retencao por ser "companhia"

3. **Story Time com Texto** - Trending
   - Narracao com legendas grandes e coloridas
   - Bom para conteudo informativo/educacional

### Sons Trending
- "original sound - [creator]" - som de narracao calma
- Musica lo-fi para backgrounds
- Sons de ASMR para produtos fisicos

### Alertas de Fadiga
- Dancas genericas (saturado)
- Transicoes muito produzidas (menos autentico)
- "Parte 1, 2, 3..." sem entrega (frustra audiencia)

### Oportunidades Identificadas
- Conteudo educacional em formato de historia
- Behind-the-scenes autentico
- Comparativos honestos (vs. concorrentes)
- User-generated content com clientes reais

### Hashtags Relevantes
#fyp #viral #{category.lower().replace(' ', '')} #dicasde{category.lower().replace(' ', '')}
"""


class CompetitorSearchInput(BaseModel):
    """Input para analise competitiva."""

    competitors: str = Field(
        ..., description="Lista de concorrentes separados por virgula"
    )
    focus_area: str = Field(
        default="ads", description="Area de foco: ads, organic, both"
    )


class CompetitiveIntelTool(BaseTool):
    """
    Tool para inteligencia competitiva.

    Em producao, consulta Meta Ad Library, faz scraping de conteudo, etc.
    Versao mock retorna dados simulados.
    """

    name: str = "Competitive Intelligence Tool"
    description: str = """
    Analisa criativos e estrategias de concorrentes.
    Use para:
    - Fazer teardown de anuncios concorrentes
    - Identificar patterns de conteudo
    - Mapear posicionamento competitivo
    - Encontrar gaps e oportunidades
    """
    args_schema: type[BaseModel] = CompetitorSearchInput

    def _run(self, competitors: str, focus_area: str = "ads") -> str:
        """Retorna dados mock de analise competitiva."""
        competitor_list = [c.strip() for c in competitors.split(",")]

        teardowns = ""
        for i, comp in enumerate(competitor_list[:3], 1):
            teardowns += f"""
### Concorrente {i}: {comp}

**Anuncios Ativos:** ~15-25 criativos

**Patterns Identificados:**
| Elemento | Observacao |
|----------|-----------|
| Gancho | Pergunta + dor ("Cansado de...?") |
| Framework | Predominante PAS |
| Prova | Depoimentos UGC |
| CTA | "Comece gratis" |
| Duracao | 15-30s mais comum |
| Estilo | UGC + algumas cenas produzidas |

**Top Criativo Analisado:**
- Gancho: Comeca com problema relatable
- Corpo: Mostra solucao com demonstracao
- CTA: Link na bio com urgencia
- Estimativa: Rodando ha 30+ dias (provavelmente winner)

**Pontos Fortes:**
- Consistencia de mensagem
- UGC de qualidade
- Frequencia de teste alta

**Oportunidades (gaps):**
- Pouco conteudo educacional
- Nao explora humor
- Sem comparativos diretos
"""

        return f"""
## Analise Competitiva
**Concorrentes Analisados:** {', '.join(competitor_list)}
**Foco:** {focus_area}

{teardowns}

## Sintese Competitiva

### O Que Todos Fazem (Saturacao)
- Ganchos baseados em dor/problema
- UGC com "pessoa real"
- CTAs genericos ("saiba mais", "link na bio")

### O Que Ninguem Faz (Oportunidade)
- Comparativos diretos e honestos
- Conteudo de entretenimento puro
- Formato serie/episodio
- Colabs com micro-influenciadores

### Recomendacao de Posicionamento
Diferenciar-se pelo TOM (mais humano/autentico) ja que
a MENSAGEM tende a ser similar no mercado.
"""


class PerformanceQueryInput(BaseModel):
    """Input para consulta de performance."""

    metric_type: str = Field(
        default="all",
        description="Tipo de metrica: engagement, conversion, retention, all",
    )
    time_range: str = Field(
        default="90d", description="Periodo: 30d, 90d, 180d, 1y"
    )


class PerformanceDataTool(BaseTool):
    """
    Tool para dados de performance historica.

    Em producao, consulta plataformas de analytics, GA4, etc.
    Versao mock retorna dados simulados.
    """

    name: str = "Performance Data Tool"
    description: str = """
    Consulta dados de performance de criativos anteriores.
    Use para:
    - Analisar metricas de criativos passados
    - Identificar top performers
    - Detectar patterns de sucesso
    - Avaliar fadiga criativa
    """
    args_schema: type[BaseModel] = PerformanceQueryInput

    def _run(self, metric_type: str = "all", time_range: str = "90d") -> str:
        """Retorna dados mock de performance."""
        return f"""
## Relatorio de Performance
**Periodo:** Ultimos {time_range}
**Metricas:** {metric_type}

### Top 5 Criativos por Performance

| Rank | Criativo | Hook Rate | CTR | CVR | ROAS |
|------|----------|-----------|-----|-----|------|
| 1 | UGC_Depoimento_Maria | 45% | 3.2% | 2.1% | 4.5x |
| 2 | PAS_Problema_Solucao | 42% | 2.8% | 1.9% | 4.2x |
| 3 | Tutorial_Como_Usar | 38% | 2.5% | 2.3% | 3.9x |
| 4 | Comparativo_Antes_Depois | 40% | 2.2% | 1.7% | 3.5x |
| 5 | Story_Fundador | 35% | 2.0% | 1.5% | 3.2x |

### Elementos Comuns nos Top Performers
- **Gancho:** Pergunta direta ou afirmacao chocante
- **Duracao:** 20-35 segundos
- **Formato:** UGC ou semi-produzido
- **CTA:** Especifico e com beneficio claro
- **Prova:** Testemunho ou demonstracao

### Elementos nos Underperformers
- Gancho generico ou lento
- Duracao > 45 segundos
- Muito "polished" (parece propaganda)
- CTA vago ("saiba mais")
- Sem elemento humano

### Analise de Fadiga
| Criativo | Inicio | Pico | Declinio | Lifecycle |
|----------|--------|------|----------|-----------|
| UGC_Maria | Sem 1 | Sem 3 | Sem 6 | ~6 semanas |
| PAS_Problema | Sem 1 | Sem 2 | Sem 5 | ~5 semanas |

**Insight:** Criativos tem lifecycle medio de 5-6 semanas antes de fadiga significativa.

### Benchmarks
| Metrica | Nosso Avg | Benchmark Mercado |
|---------|-----------|-------------------|
| Hook Rate | 35% | 30% |
| CTR | 2.1% | 1.8% |
| CVR | 1.6% | 1.2% |
| ROAS | 3.5x | 2.8x |

### Recomendacoes Data-Driven
1. Priorizar ganchos tipo pergunta (historicamente +20% hook rate)
2. Manter duracao em 20-35s (sweet spot identificado)
3. Incluir elemento humano/UGC
4. Planejar refresh criativo a cada 4-5 semanas
5. Testar variacao de CTA (oportunidade de lift)
"""
