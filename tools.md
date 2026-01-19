# Ferramentas e Integracoes

Este documento lista todas as ferramentas externas que potencializam os agentes.

## Por que Ferramentas Importam

Sem ferramentas externas, o LLM so consegue:
- Processar texto que voce envia
- Gerar texto de volta

Com ferramentas, o LLM consegue:
- Buscar informacoes na web em tempo real
- Extrair dados de redes sociais
- Acessar APIs de plataformas
- Automatizar navegador
- Processar arquivos

**Ferramentas transformam um chatbot em um agente autonomo.**

---

## 1. Apify

**O que faz:** Scraping de redes sociais (Instagram, TikTok, Facebook, LinkedIn)

**Uso no projeto:**
- Extrair posts do Instagram de clientes/concorrentes
- Baixar imagens e videos de criativos
- Coletar metricas publicas (curtidas, comentarios, views)
- Mapear conteudo de influenciadores

**Actors recomendados:**
| Actor | Uso |
|-------|-----|
| `apify/instagram-scraper` | Posts, reels, stories |
| `apify/instagram-profile-scraper` | Dados de perfil |
| `apify/tiktok-scraper` | Videos TikTok |
| `apify/facebook-pages-scraper` | Paginas Facebook |

**Exemplo de uso:**
```typescript
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });

// Extrair posts de um perfil Instagram
const run = await client.actor('apify/instagram-scraper').call({
  directUrls: ['https://www.instagram.com/monicametran/'],
  resultsType: 'posts',
  resultsLimit: 50,
});

const posts = await client.dataset(run.defaultDatasetId).listItems();
```

**Custo:** ~$49/mes (plano Starter) ou pay-as-you-go

**Documentacao:** https://apify.com/store

---

## 2. Firecrawl

**O que faz:** Scraping inteligente de paginas web com suporte a JavaScript

**Uso no projeto:**
- Extrair conteudo de sites de concorrentes
- Coletar dados de benchmarks e relatorios
- Pesquisar tendencias em blogs/portais
- Acessar Meta Ad Library

**Funcionalidades:**
| Funcao | Uso |
|--------|-----|
| `scrape` | Extrair conteudo de uma URL |
| `crawl` | Navegar por multiplas paginas |
| `map` | Descobrir URLs de um site |
| `search` | Buscar na web com scraping |
| `extract` | Extrair dados estruturados |

**Exemplo de uso (MCP):**
```typescript
// Via MCP - ja disponivel no Claude Code
const result = await mcp.firecrawl.scrape({
  url: 'https://example.com/benchmarks',
  formats: ['markdown'],
  onlyMainContent: true,
});
```

**Custo:** $19/mes (Hobby) ou $99/mes (Standard)

**Documentacao:** https://firecrawl.dev/docs

---

## 3. Playwright (MCP)

**O que faz:** Automacao de navegador para interacoes complexas

**Uso no projeto:**
- Navegar em sites que requerem login
- Capturar screenshots de anuncios
- Interagir com Meta Ad Library
- Testar fluxos de conversao

**Funcionalidades:**
| Funcao | Uso |
|--------|-----|
| `browser_navigate` | Ir para URL |
| `browser_click` | Clicar em elemento |
| `browser_type` | Digitar texto |
| `browser_snapshot` | Capturar estado da pagina |
| `browser_screenshot` | Salvar imagem |

**Exemplo de uso (MCP):**
```typescript
// Acessar Meta Ad Library
await mcp.playwright.browser_navigate({
  url: 'https://www.facebook.com/ads/library/'
});

// Buscar anuncios de um concorrente
await mcp.playwright.browser_type({
  element: 'Search input',
  ref: 'search-input',
  text: 'Vivara',
  submit: true
});

// Capturar resultados
const snapshot = await mcp.playwright.browser_snapshot();
```

**Custo:** Gratuito (open source)

**Documentacao:** https://playwright.dev/docs

---

## 4. Context7 (MCP)

**O que faz:** Acesso a documentacao atualizada de bibliotecas

**Uso no projeto:**
- Consultar docs de APIs (Meta, Google Ads)
- Buscar exemplos de codigo
- Verificar sintaxe correta

**Exemplo:**
```typescript
// Buscar documentacao
const docs = await mcp.context7.queryDocs({
  libraryId: '/facebook/facebook-nodejs-business-sdk',
  query: 'How to get ad insights'
});
```

**Custo:** Gratuito

---

## 5. Meta Ads API

**O que faz:** Acesso oficial a dados de campanhas Meta

**Uso no projeto:**
- Sync automatico de campanhas
- Metricas detalhadas por criativo
- Historico de performance
- Dados de audiencia

**Endpoints principais:**
| Endpoint | Dados |
|----------|-------|
| `/act_{ad_account_id}/insights` | Metricas agregadas |
| `/act_{ad_account_id}/ads` | Lista de anuncios |
| `/act_{ad_account_id}/adcreatives` | Criativos |
| `/{ad_id}/insights` | Metricas por anuncio |

**Exemplo:**
```typescript
import { FacebookAdsApi, AdAccount } from 'facebook-nodejs-business-sdk';

const api = FacebookAdsApi.init(accessToken);
const account = new AdAccount(`act_${adAccountId}`);

const insights = await account.getInsights(
  ['impressions', 'clicks', 'spend', 'ctr', 'cpc'],
  {
    date_preset: 'last_30d',
    level: 'ad',
  }
);
```

**Custo:** Gratuito (com limites de rate)

**Documentacao:** https://developers.facebook.com/docs/marketing-api

---

## 6. Google Ads API

**O que faz:** Acesso oficial a dados de campanhas Google

**Uso no projeto:**
- Sync de campanhas Search/Display
- Metricas de conversao
- Dados de keywords
- Performance por dispositivo

**Exemplo:**
```typescript
import { GoogleAdsApi } from 'google-ads-api';

const client = new GoogleAdsApi({
  client_id: process.env.GOOGLE_CLIENT_ID,
  client_secret: process.env.GOOGLE_CLIENT_SECRET,
  developer_token: process.env.GOOGLE_DEVELOPER_TOKEN,
});

const customer = client.Customer({
  customer_id: '123-456-7890',
  refresh_token: refreshToken,
});

const campaigns = await customer.query(`
  SELECT
    campaign.name,
    metrics.impressions,
    metrics.clicks,
    metrics.cost_micros
  FROM campaign
  WHERE segments.date DURING LAST_30_DAYS
`);
```

**Custo:** Gratuito (com limites de rate)

**Documentacao:** https://developers.google.com/google-ads/api

---

## 7. Processamento de Arquivos

### PDF (pdftotext / pdf-parse)
```typescript
import pdf from 'pdf-parse';

const dataBuffer = fs.readFileSync('relatorio.pdf');
const data = await pdf(dataBuffer);
console.log(data.text);
```

### Excel (xlsx)
```typescript
import * as XLSX from 'xlsx';

const workbook = XLSX.readFile('campanhas.xlsx');
const sheet = workbook.Sheets[workbook.SheetNames[0]];
const data = XLSX.utils.sheet_to_json(sheet);
```

### CSV (papaparse)
```typescript
import Papa from 'papaparse';

const result = Papa.parse(csvString, { header: true });
const data = result.data;
```

---

## 8. Analise Visual de Criativos

### Claude Vision (Built-in)

**O que faz:** Analisa imagens diretamente no prompt

**Uso no projeto:**
- Descrever composicao visual de criativos
- Identificar elementos (pessoas, produtos, texto)
- Comparar estilos visuais entre criativos
- Extrair texto de imagens (OCR)

**Exemplo:**
```typescript
const response = await anthropic.messages.create({
  model: "claude-sonnet-4-20250514",
  max_tokens: 1024,
  messages: [{
    role: "user",
    content: [
      {
        type: "image",
        source: {
          type: "url",
          url: "https://example.com/criativo.jpg"
        }
      },
      {
        type: "text",
        text: "Analise este criativo de anuncio. Descreva: 1) Composicao visual, 2) Cores predominantes, 3) Presenca humana, 4) Texto visivel, 5) Qualidade geral"
      }
    ]
  }]
});
```

**Custo:** Incluso no uso do Claude

---

### Google Cloud Vision API

**O que faz:** Analise automatizada de imagens com ML

**Uso no projeto:**
- Detectar objetos e labels automaticamente
- Analise de sentimento facial
- Detectar texto (OCR avancado)
- Safe search (conteudo apropriado)
- Detectar logos de marcas

**Exemplo:**
```typescript
import vision from '@google-cloud/vision';

const client = new vision.ImageAnnotatorClient();

const [result] = await client.annotateImage({
  image: { source: { imageUri: 'https://example.com/criativo.jpg' } },
  features: [
    { type: 'LABEL_DETECTION', maxResults: 10 },
    { type: 'FACE_DETECTION' },
    { type: 'TEXT_DETECTION' },
    { type: 'IMAGE_PROPERTIES' }, // cores dominantes
    { type: 'OBJECT_LOCALIZATION' },
  ],
});

// Retorna: labels, faces, texto, cores, objetos com bounding boxes
```

**Custo:** $1.50/1000 imagens (primeiras 1000/mes gratis)

**Documentacao:** https://cloud.google.com/vision/docs

---

### Replicate (Modelos de Visao)

**O que faz:** Rodar modelos de ML para analise visual

**Modelos uteis:**
| Modelo | Uso |
|--------|-----|
| `salesforce/blip` | Descricao automatica de imagens |
| `llava-hf/llava-1.5` | Analise visual conversacional |
| `facebook/detectron2` | Deteccao de objetos |

**Exemplo:**
```typescript
import Replicate from 'replicate';

const replicate = new Replicate();

// BLIP - descrever imagem
const description = await replicate.run(
  "salesforce/blip:2e1dddc8621f72155f24cf2e0adbde548458d3cab9f00c0139eea840d0ac4746",
  {
    input: {
      image: "https://example.com/criativo.jpg",
      task: "image_captioning"
    }
  }
);
```

**Custo:** Pay-per-use (~$0.0023/execucao para BLIP)

**Documentacao:** https://replicate.com/explore

---

## 9. Geracao de Imagens

### DALL-E 3 (OpenAI)

**O que faz:** Gera imagens a partir de texto

**Uso no projeto:**
- Criar mockups de criativos
- Gerar variacoes visuais para teste
- Criar storyboards para videos

**Exemplo:**
```typescript
import OpenAI from 'openai';

const openai = new OpenAI();

const response = await openai.images.generate({
  model: "dall-e-3",
  prompt: "Anuncio elegante de joalheria com colar de ouro em fundo escuro, iluminacao suave, estilo premium minimalista",
  n: 1,
  size: "1024x1024",
  quality: "hd",
  style: "vivid"
});

const imageUrl = response.data[0].url;
```

**Custo:** $0.040/imagem (1024x1024 HD)

**Documentacao:** https://platform.openai.com/docs/guides/images

---

### Ideogram

**O que faz:** Gera imagens com texto legivel (melhor que DALL-E para texto)

**Uso no projeto:**
- Criativos que precisam de texto overlay
- Banners com headlines
- Posts para feed com copy

**Exemplo:**
```typescript
const response = await fetch('https://api.ideogram.ai/generate', {
  method: 'POST',
  headers: {
    'Api-Key': process.env.IDEOGRAM_API_KEY,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    image_request: {
      prompt: "Elegant jewelry ad with text 'AURA Collection' in gold letters, dark background, minimalist style",
      model: "V_2",
      magic_prompt_option: "AUTO"
    }
  })
});
```

**Custo:** $0.08/imagem (plano Pro)

**Documentacao:** https://ideogram.ai/api

---

### Flux (via Replicate)

**O que faz:** Modelo open-source de alta qualidade

**Uso no projeto:**
- Geracao de imagens de alta qualidade
- Alternativa mais barata ao DALL-E
- Mais controle sobre estilo

**Exemplo:**
```typescript
const output = await replicate.run(
  "black-forest-labs/flux-1.1-pro",
  {
    input: {
      prompt: "Luxury jewelry advertisement, gold necklace on velvet, studio lighting, high fashion photography style",
      aspect_ratio: "1:1",
      output_format: "webp"
    }
  }
);
```

**Custo:** ~$0.04/imagem

---

## 10. Geracao de Videos

### Runway ML (Gen-3 Alpha)

**O que faz:** Gera videos a partir de texto ou imagem

**Uso no projeto:**
- Criar videos de produto
- Animar imagens estaticas
- Gerar B-roll para edicao

**Exemplo:**
```typescript
const response = await fetch('https://api.runwayml.com/v1/generate', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${process.env.RUNWAY_API_KEY}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    model: "gen3a_turbo",
    prompt: "Slow motion of gold jewelry pieces falling elegantly, dark background, cinematic lighting",
    duration: 5, // segundos
    ratio: "16:9"
  })
});
```

**Custo:** $0.05/segundo de video

**Documentacao:** https://docs.runwayml.com/

---

### HeyGen

**O que faz:** Cria videos com avatares de IA falando

**Uso no projeto:**
- Videos de apresentacao de produto
- Depoimentos sinteticos para teste
- Conteudo para Stories/Reels

**Exemplo:**
```typescript
const response = await fetch('https://api.heygen.com/v2/video/generate', {
  method: 'POST',
  headers: {
    'X-Api-Key': process.env.HEYGEN_API_KEY,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    video_inputs: [{
      character: {
        type: "avatar",
        avatar_id: "Angela-inTshirt-20220820",
        avatar_style: "normal"
      },
      voice: {
        type: "text",
        input_text: "Conheca a nova colecao AURA. Joias que contam a sua historia.",
        voice_id: "pt-BR-FranciscaNeural"
      }
    }],
    dimension: { width: 1080, height: 1920 } // formato Stories
  })
});
```

**Custo:** $24/mes (Creator) - 15 minutos de video

**Documentacao:** https://docs.heygen.com/

---

### Luma AI (Dream Machine)

**O que faz:** Gera videos cinematograficos de alta qualidade

**Uso no projeto:**
- Videos de produto premium
- Transicoes cinematograficas
- Conteudo aspiracional

**Custo:** $29.99/mes (Standard) - 120 geracoes

**Documentacao:** https://lumalabs.ai/dream-machine/api

---

## 11. Voz e Audio

### ElevenLabs

**O que faz:** Sintese de voz ultra-realista

**Uso no projeto:**
- Narracao para videos
- Vozes para avatares
- Audio para Stories

**Exemplo:**
```typescript
import { ElevenLabsClient } from "elevenlabs";

const client = new ElevenLabsClient({ apiKey: process.env.ELEVENLABS_API_KEY });

const audio = await client.generate({
  voice: "Rachel",
  text: "Descubra a elegancia atemporal da colecao AURA.",
  model_id: "eleven_multilingual_v2"
});

// Salvar audio
fs.writeFileSync("narration.mp3", audio);
```

**Custo:** $5/mes (Starter) - 30k caracteres

**Documentacao:** https://elevenlabs.io/docs

---

## 12. Biblioteca de Criativos

### Foreplay

**O que faz:** Biblioteca de anuncios salvos + analise

**Uso no projeto:**
- Salvar anuncios de concorrentes
- Organizar swipe files
- Analisar tendencias de criativos

**Custo:** $49/mes

**Documentacao:** https://foreplay.co/

---

### AdCreative.ai

**O que faz:** Gera e analisa criativos de anuncios

**Uso no projeto:**
- Gerar variacoes de anuncios
- Score de performance previsto
- A/B testing de criativos

**Custo:** $29/mes (Starter)

**Documentacao:** https://www.adcreative.ai/

---

## Configuracao de MCP Servers

No arquivo `.mcp.json` ou via Claude Code settings:

```json
{
  "mcpServers": {
    "firecrawl": {
      "command": "npx",
      "args": ["-y", "firecrawl-mcp"],
      "env": {
        "FIRECRAWL_API_KEY": "${FIRECRAWL_API_KEY}"
      }
    },
    "playwright": {
      "command": "npx",
      "args": ["@anthropic/mcp-playwright"]
    },
    "context7": {
      "command": "npx",
      "args": ["-y", "@anthropic/context7-mcp"]
    }
  }
}
```

---

## Matriz de Ferramentas por Agente

| Agente | Ferramentas |
|--------|-------------|
| **Pesquisador** | Firecrawl, Apify, Playwright, WebSearch |
| **Analista** | xlsx, pdf-parse, Meta API, Google API |
| **Padroes** | (usa output do Analista) |
| **Criativo** | Context7 (para frameworks) |
| **Estrategico** | (consolida outputs) |

---

## Custos Mensais Estimados

| Ferramenta | Plano | Custo |
|------------|-------|-------|
| Apify | Starter | $49 |
| Firecrawl | Standard | $99 |
| Playwright | Open source | $0 |
| Meta API | Gratuito | $0 |
| Google API | Gratuito | $0 |
| **Total** | | ~$150/mes |

*Pode reduzir usando pay-as-you-go no Apify se volume for baixo*

---

## Boas Praticas

1. **Cache agressivo**: Nao refazer scraping do mesmo conteudo
2. **Rate limiting**: Respeitar limites das APIs
3. **Fallbacks**: Se Apify falhar, tentar Firecrawl
4. **Logs**: Registrar todas as chamadas externas
5. **Custos**: Monitorar uso para evitar surpresas
