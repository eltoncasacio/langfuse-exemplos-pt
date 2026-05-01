# Guia Completo Langfuse — Do Zero à Produção

> **Versão do Guia:** 1.2 · Abril 2026
> **Langfuse Platform:** v3 (v3.171.0) · **Python SDK:** v4 (4.5.1) · **JS/TS SDK:** v5
> **Próxima revisão:** Quando houver breaking change no SDK ou nova major version da plataforma

---

## Como usar este guia

Este documento funciona em três modos:

1. **Curso sequencial** — Siga os módulos de 01 a 10 na ordem. Cada módulo tem pré-requisitos claros.
2. **Guia de consulta rápida** — Use o sumário para ir direto ao tópico. Cada seção é autocontida.
3. **Dicionário** — A seção de Glossário no final cobre todos os termos técnicos do ecossistema Langfuse.

---

## Sumário

- [Módulo 01 — Contexto e por que Langfuse](#módulo-01--contexto-e-por-que-langfuse)
- [Módulo 02 — Arquitetura e conceitos fundamentais](#módulo-02--arquitetura-e-conceitos-fundamentais)
- [Módulo 03 — Setup inicial (Cloud e Self-Hosted)](#módulo-03--setup-inicial-cloud-e-self-hosted)
- [Módulo 04 — Primeiros traces com o SDK](#módulo-04--primeiros-traces-com-o-sdk)
- [Módulo 05 — Integrações com frameworks](#módulo-05--integrações-com-frameworks)
- [Módulo 06 — Prompt management](#módulo-06--prompt-management)
- [Módulo 07 — Evaluation (evals)](#módulo-07--evaluation-evals)
- [Módulo 08 — Analytics, dashboards e métricas](#módulo-08--analytics-dashboards-e-métricas)
- [Módulo 09 — Produção, escala e segurança](#módulo-09--produção-escala-e-segurança)
- [Módulo 10 — Mercado de trabalho e futuro](#módulo-10--mercado-de-trabalho-e-futuro)
- [Glossário Langfuse](#glossário-langfuse)
- [Mapa de versões e compatibilidade](#mapa-de-versões-e-compatibilidade)
- [Recursos e links oficiais](#recursos-e-links-oficiais)
- [Prática final](#prática-final)
- [Changelog do guia](#changelog-do-guia)

---

## Módulo 01 — Contexto e por que Langfuse

### O problema que Langfuse resolve

Aplicações LLM são não-determinísticas: o mesmo input pode gerar outputs diferentes. Em pipelines multi-step (RAG, agentes, tool-calling), localizar onde algo deu errado sem observabilidade é adivinhação pura. Langfuse resolve isso trazendo visibilidade total sobre cada chamada, cada prompt, cada custo e cada decisão dentro de uma aplicação LLM.

### Posicionamento no mercado (abril 2026)

- **Licença:** MIT — 100% open-source, mesmo código no cloud e self-hosted
- **Adoção:** 26.000+ GitHub stars, ~24M downloads mensais do SDK Python via PyPI (~800k/dia)
- **Comunidade:** Discord ativo, GitHub Discussions (1.300+ threads de suporte, 1.100+ threads de roadmap), cookbook com dezenas de exemplos
- **Origem:** Y Combinator Batch W23 — mesma aceleradora de Stripe, Airbnb, Dropbox
- **Aquisição pela ClickHouse (2026):** O ClickHouse (o banco OLAP que já era o backend do Langfuse v3) adquiriu o Langfuse. O que muda: mais velocidade de desenvolvimento, mais recursos de engenharia, melhor compliance enterprise. O que NÃO muda: continua open-source (MIT), continua self-hostable, Cloud continua rodando normalmente. Os fundadores (Marc Klingen, Max Deichmann, Clemens Rawert) permanecem liderando o produto.
- **Competidores:** LangSmith (closed-source, LangChain), Braintrust (SaaS enterprise), Arize Phoenix (ML observability)
- **Diferencial principal:** Framework-agnostic. Funciona com qualquer stack — OpenAI SDK direto, Pydantic AI, Vercel AI SDK, LangChain, LlamaIndex, LiteLLM, n8n, etc.

### Por que aprender Langfuse agora

1. O mercado está migrando de frameworks acoplados (LangChain) para SDKs diretos e leves
2. Langfuse é a plataforma open-source que acompanha essa migração
3. A aquisição pela ClickHouse garante longevidade, investimento contínuo e estabilidade — sem risco de shutdown de startup
4. Empresas buscam profissionais que entendam LLMOps — não só "usar o ChatGPT"
5. Self-hosting é requisito em indústrias reguladas (saúde, finanças, governo)

### Tempo estimado para completar este guia

| Perfil | Tempo estimado |
|--------|---------------|
| Dev Python/JS com experiência em APIs | 2-3 semanas (2h/dia) |
| Dev júnior com noções de LLM | 4-5 semanas (2h/dia) |
| Gestor técnico (overview sem hands-on) | 3-4 dias (módulos 01, 02, 08, 10) |

---

## Módulo 02 — Arquitetura e conceitos fundamentais

### Modelo de dados — a espinha dorsal

Langfuse organiza toda a observabilidade em torno de três entidades:

```
Trace (uma requisição ou operação completa)
├── Span (um passo genérico dentro do trace)
│   ├── Generation (uma chamada específica a um LLM)
│   └── Span (sub-passo qualquer)
└── Score (avaliação numérica ou categórica atrelada ao trace)
```

**Trace:** Representa uma requisição end-to-end. Ex: um usuário pergunta algo → o sistema faz RAG → chama o LLM → retorna resposta. Tudo isso é UM trace.

**Observation:** Termo genérico para qualquer passo dentro de um trace. Pode ser:
- **Span:** operação genérica (busca no banco, chamada de API, processamento)
- **Generation:** chamada específica a um modelo LLM (contém input/output/tokens/custo)

**Score:** Avaliação atrelada a um trace ou observation. Pode vir de:
- Feedback do usuário (thumbs up/down)
- LLM-as-a-Judge (outro LLM avalia a resposta)
- Avaliação humana (annotation queue)
- Score programático (custom eval)

### Modelo observation-centric (v4 SDK)

A grande mudança no SDK v4 (março 2026) é que atributos como `user_id`, `session_id`, `metadata` e `tags` agora se propagam para CADA observation, não ficam só no trace. Isso permite queries single-table sem JOINs caros — performance muito melhor em escala.

```python
# Antes (v3) — atributos só no trace
langfuse.update_current_trace(user_id="user-123")

# Agora (v4) — propagação automática para todas as observations filhas
from langfuse import get_client, propagate_attributes

langfuse = get_client()

with langfuse.start_as_current_observation(name="meu-pipeline") as span:
    with propagate_attributes(user_id="user-123", session_id="sess-abc"):
        # Tudo criado dentro deste bloco herda user_id e session_id
        resultado = minha_funcao_llm(input)
```

### Arquitetura da plataforma (self-hosted v3)

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│  Langfuse    │────▶│    Redis     │────▶│   Langfuse   │
│  Web (API +  │     │  (cache +   │     │   Worker     │
│  Console UI) │     │   queue)    │     │  (background │
└──────┬───────┘     └─────────────┘     │   tasks)     │
       │                                  └──────┬───────┘
       │                                         │
       ▼                                         ▼
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│  PostgreSQL  │     │  ClickHouse  │     │  S3 / MinIO  │
│  (metadata,  │     │  (traces,    │     │  (blob       │
│  config,     │     │  observations│     │   storage)   │
│  auth)       │     │  scores)     │     │              │
└─────────────┘     └──────────────┘     └──────────────┘
```

**Por que ClickHouse?** Langfuse migrou traces/observations/scores do PostgreSQL para ClickHouse na v3. O motivo: Postgres engasgava com milhões de rows de dados de observabilidade. ClickHouse é um banco OLAP otimizado para agregações massivas e queries de séries temporais.

**PostgreSQL** continua existindo para metadados, configuração, autenticação e prompt management.

**Redis** serve como cache e fila de processamento.

**S3/MinIO** armazena blobs (inputs/outputs grandes, imagens multimodais).

### Fluxo de ingestão

1. SDK envia traces em batch para Langfuse Web via HTTP
2. Langfuse Web escreve imediatamente no S3 e enfileira referência no Redis
3. Langfuse Worker pega da fila e persiste no ClickHouse
4. Dados disponíveis para consulta no Console UI

---

## Módulo 03 — Setup inicial (Cloud e Self-Hosted)

### Opção 1: Langfuse Cloud (recomendado para começar)

**Free tier:** 50.000 observations/mês — sem cartão de crédito.

1. Acesse `https://cloud.langfuse.com` e crie uma conta
2. Crie uma **Organization** e um **Project**
3. Vá em **Settings → API Keys** e copie:
   - `LANGFUSE_PUBLIC_KEY` (pk-lf-...)
   - `LANGFUSE_SECRET_KEY` (sk-lf-...)
4. Pronto. Configure as env vars na sua aplicação.

**Regiões disponíveis:**
- EU: `https://cloud.langfuse.com`
- US: `https://us.cloud.langfuse.com`
- Japan: `https://jp.cloud.langfuse.com` (novo em abril 2026)
- HIPAA: `https://hipaa.cloud.langfuse.com` (região dedicada para saúde)

**Planos Cloud (preços verificados em abril 2026):**
| Plano | Preço | Units incluídas | Retenção de dados | Usuários |
|-------|-------|----------------|-------------------|----------|
| Hobby | $0 | 50k/mês | 30 dias | 2 |
| Core | $29/mês | 100k/mês | 90 dias | Ilimitados |
| Pro | $199/mês | 100k/mês | 3 anos | Ilimitados |
| Enterprise | a partir de $2.499/mês | customizado | customizado | Ilimitados |

**Excedente:** $8 por 100k units adicionais (desconto por volume disponível).
**Nota:** "Unit" = cada trace, span ou score conta como 1 unit.

### Opção 2: Self-hosted com Docker Compose (dev/teste)

**Requisitos mínimos:** Docker, Docker Compose, 4 vCPUs, 16GB RAM, 100GB disco.

```bash
# Clone o repositório
git clone https://github.com/langfuse/langfuse.git
cd langfuse

# Suba os containers
docker compose up

# Aguarde ~2-3 minutos até langfuse-web-1 logar "Ready"
# Acesse http://localhost:3000
```

**Limitações do Docker Compose:**
- Sem alta disponibilidade
- Sem escalabilidade horizontal (escale verticalmente com VM maior)
- Sem backup automático
- Ideal para: testar, desenvolver, POCs, times pequenos

### Opção 3: Self-hosted com Kubernetes (produção)

Para produção com alta disponibilidade, use Helm charts:
- Mínimo 2 instâncias do Langfuse Web
- Auto-scaling quando CPU > 50%
- PostgreSQL gerenciado (RDS, Cloud SQL, etc.)
- ClickHouse gerenciado ou dedicado
- Redis gerenciado (ElastiCache, Memorystore, etc.)
- S3 ou equivalente para blob storage

**Custo estimado infra self-hosted (produção):** ~$100-300/mês no AWS/GCP.

### Opção recomendada por estágio

| Estágio | Recomendação |
|---------|-------------|
| Aprendendo | Cloud Free |
| POC/MVP | Cloud Free ou Core |
| Produção pequena (< 500k traces/mês) | Cloud Pro |
| Produção + compliance | Self-hosted Kubernetes |
| Produção + alto volume (1M+ traces) | Self-hosted (economia significativa) |

---

## Módulo 04 — Primeiros traces com o SDK

### Objetivo deste módulo

Ao final deste módulo você deve conseguir rodar um script local, gerar traces no Langfuse Cloud e encontrar latência, tokens e custo no dashboard. O exemplo funcional está em `src/primeiro_trace_tres_chamadas.py`.

### Passo 1: criar conta, organização e projeto

1. Acesse `https://cloud.langfuse.com` para região EU ou `https://us.cloud.langfuse.com` para região US.
2. Crie sua conta.
3. Crie uma **Organization**. Pense nela como a empresa ou grupo.
4. Crie um **Project**. Pense nele como a aplicação que você quer observar.
5. Entre no projeto e vá em **Settings → API Keys**.
6. Copie `LANGFUSE_PUBLIC_KEY` e `LANGFUSE_SECRET_KEY`.

Use a mesma região no dashboard e no código. Se você criou o projeto em US, use `https://us.cloud.langfuse.com`.

### Passo 2: preparar o ambiente local

Na raiz deste repositório:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Para também rodar lint e checagem estática:

```bash
pip install -r requirements-dev.txt
python -m ruff check src
python -m pyright src
```

Use `.env.example` como modelo e crie ou edite o arquivo `.env`:

```bash
LANGFUSE_PUBLIC_KEY="pk-lf-..."
LANGFUSE_SECRET_KEY="sk-lf-..."
LANGFUSE_BASE_URL="https://us.cloud.langfuse.com"
OPENAI_API_KEY="sk-proj-..."
OPENAI_MODEL="gpt-4o-mini"
```

`OPENAI_MODEL` é opcional. Se não existir, os exemplos usam `gpt-4o-mini`.

### Passo 3: rodar o primeiro exemplo funcional

```bash
source .venv/bin/activate
python src/primeiro_trace_tres_chamadas.py
```

O script faz três chamadas à OpenAI dentro de uma função decorada com `@observe()`. A função vira o span pai `pipeline-comparacao-carros`, e cada chamada OpenAI vira uma generation filha chamada `chamada-openai-1`, `chamada-openai-2` e `chamada-openai-3`.

No final, o script imprime um `Trace ID`. Use esse ID no dashboard caso queira localizar exatamente a execução gerada.

Trecho principal do script:

```python
@observe(name="pipeline-comparacao-carros")
def gerar_tres_respostas(perguntas: list[str]) -> list[str]:
    with propagate_attributes(
        user_id="aluno-langfuse-001",
        session_id="aula-primeiro-trace",
        tags=["tutorial", "primeiro-trace", "openai"],
        metadata={"canal": "terminal"},
    ):
        respostas = []
        for indice, pergunta in enumerate(perguntas, start=1):
            response = client.chat.completions.create(
                name=f"chamada-openai-{indice}",
                model=modelo_padrao(),
                messages=[{"role": "user", "content": pergunta}],
            )
            respostas.append(response.choices[0].message.content or "")
        return respostas
```

### Passo 4: abrir e ler o trace no dashboard

1. Abra o projeto no Langfuse.
2. Vá em **Tracing** ou **Traces/Observations**, dependendo da UI ativa.
3. Filtre por tag `primeiro-trace` ou por session `aula-primeiro-trace`.
4. Abra o trace mais recente.
5. Clique nas generations `chamada-openai-*`.
6. Procure os campos de latência/duração, modelo, input tokens, output tokens, total tokens e custo.

Se você estiver no **Fast Preview**, a tabela é mais focada em observations. Nesse caso, procure diretamente as linhas `chamada-openai-1`, `chamada-openai-2` e `chamada-openai-3`.

### Erros comuns

- `ModuleNotFoundError: No module named 'openai'`: rode `pip install -r requirements.txt`.
- `Variaveis obrigatorias ausentes`: falta alguma chave no `.env`.
- Trace não aparece: confirme a região em `LANGFUSE_BASE_URL` e chame `get_client().flush()` em scripts curtos. Os exemplos deste repositório já fazem isso.
- Custo vazio: confirme se o modelo usado tem preço cadastrado no Langfuse e se a resposta da OpenAI retornou usage/tokens.

---

## Módulo 05 — Integrações com frameworks

### Integrações nativas (80+ disponíveis)

Langfuse funciona com qualquer linguagem/framework que suporte OpenTelemetry. Além disso, oferece integrações nativas otimizadas:

**Frameworks de agentes:**
- OpenAI Agents SDK
- Claude Agent SDK (Python e JS)
- LangChain / LangGraph
- LlamaIndex
- Pydantic AI
- CrewAI, AutoGen, DSPy
- Vercel AI SDK
- Spring AI (Java)

**Gateways e proxies:**
- LiteLLM (proxy/gateway)
- OpenRouter

**Plataformas low-code:**
- n8n
- Dify
- Langflow
- OpenWebUI

**Ferramentas de dev:**
- Claude Code
- Cursor

### Exemplo: Integração com OpenAI SDK (a mais comum)

A forma mais simples: use o drop-in replacement do Langfuse. Basta trocar o import.

```python
from langfuse import get_client
from langfuse.openai import OpenAI  # pyright: ignore[reportPrivateImportUsage]

client = OpenAI()

# Use normalmente — tudo é trackeado automaticamente
def gerar_descricao_carro(modelo: str) -> str:
    response = client.chat.completions.create(
        name="descricao-carro",
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"Gere uma descrição de venda para: {modelo}"
        }],
        metadata={"tipo": "descricao"}
    )
    get_client().flush()
    return response.choices[0].message.content
```

**Nota sobre tipagem:** O `OpenAI` importado de `langfuse.openai` é o mesmo objeto que `openai.OpenAI` — não é uma subclasse, é a mesma classe com monkey-patching nos métodos. Por isso, **não use `client: Any = OpenAI()`**. O tipo é inferido corretamente pelo Pyright e você mantém autocompletion e type-checking.

Se preferir mais controle, combine com `@observe()`:

```python
from langfuse import get_client, observe
from langfuse.openai import OpenAI  # pyright: ignore[reportPrivateImportUsage]

client = OpenAI()

@observe()  # cria span pai
def pipeline_descricao(modelo: str) -> str:
    # A chamada OpenAI vira generation filha automaticamente
    response = client.chat.completions.create(
        name="descricao-carro",
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"Descreva: {modelo}"}]
    )
    return response.choices[0].message.content

print(pipeline_descricao("Honda Civic 2024"))
get_client().flush()
```

### Exemplo: Integração com Google Gemini (3 abordagens)

O Langfuse suporta Gemini de três formas. Escolha conforme sua necessidade:

| Abordagem | Pacote | Features nativas do Gemini | Esforco |
|-----------|--------|--------------------------|---------|
| A: SDK `google-genai` + OpenInference | `openinference-instrumentation-google-genai` | Sim (todas) | Baixo (2 linhas extras) |
| B: Vertex AI + OpenInference | `openinference-instrumentation-vertexai` | Sim (via GCP) | Baixo (2 linhas extras) |
| C: Endpoint OpenAI-compatible | `langfuse.openai` (drop-in) | Nao (subset) | Minimo (trocar base_url) |

#### Abordagem A: SDK nativo `google-genai` + instrumentacao OpenTelemetry (recomendada)

Forma principal documentada pelo Langfuse. Acesso completo a todas as features do Gemini (thinking mode, grounding, context caching, function calling nativo, etc.).

**Instalar:**

```bash
pip install google-genai langfuse openinference-instrumentation-google-genai
```

**Setup e uso:**

```python
import os
from langfuse import get_client

os.environ["GOOGLE_API_KEY"] = "..."

# Inicializa Langfuse (usa LANGFUSE_PUBLIC_KEY, SECRET_KEY e BASE_URL do .env)
langfuse = get_client()

# Instrumenta o SDK do Google — faca isso UMA vez, antes de qualquer chamada
from openinference.instrumentation.google_genai import GoogleGenAIInstrumentor
GoogleGenAIInstrumentor().instrument()

# Use o SDK normalmente — tudo e trackeado automaticamente
from google import genai

client = genai.Client()

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="O que e o Langfuse?",
)
print(response.text)

langfuse.flush()
```

**Com `@observe()` e `propagate_attributes()` para enriquecer os traces:**

```python
from langfuse import get_client, observe, propagate_attributes
from google import genai

langfuse = get_client()
client = genai.Client()

@observe()
def meu_pipeline_gemini(pergunta: str) -> str:
    with propagate_attributes(
        user_id="user-123",
        session_id="sessao-gemini",
        tags=["gemini", "tutorial"],
    ):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=pergunta,
        )
        return response.text

print(meu_pipeline_gemini("Quais as vantagens do Gemini?"))
langfuse.flush()
```

#### Abordagem B: Vertex AI (para deploys em GCP)

Use se voce acessa Gemini pelo Google Cloud Platform.

```bash
pip install langfuse google-cloud-aiplatform openinference-instrumentation-vertexai
```

```python
from openinference.instrumentation.vertexai import VertexAIInstrumentor
VertexAIInstrumentor().instrument()

import vertexai
from vertexai.generative_models import GenerativeModel

vertexai.init(project="seu-project-id", location="us-central1")
model = GenerativeModel("gemini-2.5-flash")

resp = model.generate_content("O que e o Langfuse?")
print(resp.text)
```

#### Abordagem C: Endpoint OpenAI-compatible do Google (migracao rapida)

Usa o gateway OpenAI-compatible do Google. Funciona com o drop-in `langfuse.openai`. Ideal para migrar codigo OpenAI existente para Gemini sem mudar a estrutura.

```python
import os
from langfuse.openai import OpenAI  # pyright: ignore[reportPrivateImportUsage]

client = OpenAI(
    api_key=os.environ["GOOGLE_API_KEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

response = client.chat.completions.create(
    model="gemini-2.5-pro",
    messages=[
        {"role": "system", "content": "Voce e um assistente util."},
        {"role": "user", "content": "O que e o Langfuse?"},
    ],
    name="gemini-via-openai",
    metadata={"provider": "google"},
)
print(response.choices[0].message.content)
```

**Trade-offs da Abordagem C:** Voce perde acesso a features exclusivas do Gemini (thinking mode, context caching, grounding, function calling nativo). O endpoint OpenAI-compatible expoe apenas um subset da API. Use quando quiser trocar o modelo sem alterar a estrutura do codigo.

### Exemplo: Integração com LiteLLM (múltiplos providers)

```python
import os
import litellm

os.environ["LANGFUSE_PUBLIC_KEY"] = "pk-lf-..."
os.environ["LANGFUSE_SECRET_KEY"] = "sk-lf-..."
os.environ["LANGFUSE_BASE_URL"] = "https://cloud.langfuse.com"

litellm.callbacks = ["langfuse_otel"]

# Agora qualquer chamada via litellm é automaticamente trackeada
response = litellm.completion(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Olá!"}]
)
```

### Exemplo: Integração com n8n

Como você já usa n8n na distribuição de leads, a integração é direta. O Langfuse aparece como nó na lista de integrações do n8n. Configure com suas API keys e cada execução de workflow com LLM será trackeada automaticamente.

### Exemplo: Integração via OpenTelemetry puro

Para linguagens sem SDK nativo (Java, Go, Rust) ou ferramentas que já emitem OTEL:

```bash
# Configure via variáveis de ambiente padrão OTEL:
OTEL_EXPORTER_OTLP_TRACES_ENDPOINT="https://cloud.langfuse.com/api/public/otel/v1/traces"
OTEL_EXPORTER_OTLP_TRACES_HEADERS="Authorization=Basic <base64(public_key:secret_key)>"
OTEL_EXPORTER_OTLP_TRACES_PROTOCOL="http/protobuf"

# Para Fast Preview em tempo real, adicione:
# x-langfuse-ingestion-version=4 ao header acima

# Nota: Langfuse suporta OTLP over HTTP (JSON e protobuf). gRPC NÃO é suportado.
```

---

## Módulo 06 — Prompt management

### O que é

Prompt Management é o lugar onde você guarda, versiona e promove prompts sem precisar alterar código a cada ajuste. Na prática, o Langfuse vira o repositório oficial dos prompts da aplicação.

### Quando usar

Use Prompt Management quando o texto do prompt muda com frequência, quando pessoas não técnicas precisam revisar prompts, quando você quer comparar versões ou quando precisa saber qual versão gerou cada resposta.

Evite começar por ele no primeiro dia se você ainda nem gera traces. Primeiro faça o Módulo 04 funcionar. Depois mova os prompts para o Langfuse.

### Passo a passo via dashboard

1. Abra seu projeto no Langfuse.
2. Vá em **Prompts**.
3. Clique em **New Prompt**.
4. Escolha **Text** para prompt simples ou **Chat** para mensagens com `system`, `user` e `assistant`.
5. Use um nome estável, por exemplo `descricao-carro`.
6. Escreva o template com variáveis: `Descreva o {{modelo}} com preco {{preco}} e km {{km}}`.
7. Salve. O Langfuse cria a versão `v1`.
8. Aplique a label `production` na versão que o código deve usar.

Labels são ponteiros. A label `production` pode apontar para `v1` hoje e para `v2` amanhã sem mudar o código.

### Implementação funcional via SDK

Rode:

```bash
python src/criar_gerenciar_prompt.py
```

O script faz quatro coisas:

1. Cria ou versiona o prompt `descricao-carro`.
2. Marca a versão com a label `production`.
3. Busca o prompt ativo com `get_prompt("descricao-carro")`.
4. Compila as variáveis e usa o resultado em uma chamada OpenAI rastreada.

Código essencial:

```python
langfuse.create_prompt(
    name="descricao-carro",
    prompt="Você é um vendedor. Descreva o {{modelo}} (preço: {{preco}}, km: {{km}}).",
    type="text",
    labels=["production"],
)

prompt = langfuse.get_prompt("descricao-carro")
prompt_compilado = prompt.compile(
    modelo="Honda Civic 2024",
    preco="R$ 135.000",
    km="0",
)
```

### Boas práticas

- Use nomes por domínio: `lead-qualification-whatsapp`, `descricao-carro-olx`.
- Nunca busque “a versão mais nova” sem critério em produção; busque a label `production`.
- Use labels como `staging`, `production`, `ab-test-a` e `ab-test-b`.
- Coloque variáveis no template e valores no código. Exemplo: `{{modelo}}`, não “Honda Civic” fixo.
- Registre `prompt_name` e `prompt_version` em metadata quando fizer a chamada LLM.
- Teste uma nova versão em dataset/experiment antes de mover a label `production`.

---

## Módulo 07 — Evaluation (evals)

### O que é uma avaliação

Um **score** é uma avaliação gravada no Langfuse. Pode ser nota numérica, categoria, booleano ou texto. Você pode criar score com feedback humano, regra de código ou LLM-as-a-Judge.

### Primeiro: avaliação programática funcional

Rode:

```bash
python src/llm_as_judge_programatico.py
```

Esse exemplo é o caminho mais simples para entender LLM-as-a-Judge antes de configurar automação no dashboard. Ele faz:

1. Gera uma resposta candidata.
2. Chama outro prompt pedindo que o modelo aja como juiz.
3. Recebe JSON com `score` e `reason`.
4. Grava o score no trace com `score_current_trace()`.

Trecho principal:

```python
julgamento = julgar_resposta(pergunta, resposta)

langfuse.score_current_trace(
    name="relevancia-llm-as-judge",
    value=float(julgamento["score"]),
    data_type="NUMERIC",
    comment=julgamento.get("reason", ""),
)
```

Depois de rodar, abra o trace e procure a seção de **Scores**. Você deve ver `relevancia-llm-as-judge`.

### LLM-as-a-Judge pelo dashboard

Use o dashboard quando quiser avaliar muitos traces automaticamente.

1. Abra **Settings → LLM Connections**.
2. Cadastre uma conexão com o provedor que será usado pelo juiz, por exemplo OpenAI.
3. Vá em **Evaluators** ou **Evals**.
4. Clique em **Set up Evaluator**.
5. Escolha um evaluator gerenciado, se existir para seu caso, ou crie um custom evaluator.
6. Defina o modelo juiz. Prefira um modelo que suporte saída estruturada.
7. Escolha o alvo: **Observation** para avaliar uma chamada específica ou **Trace** para avaliar o fluxo completo.
8. Configure filtros, por exemplo `name = resposta-candidata` ou tag `tutorial`.
9. Defina a escala: `NUMERIC` de 0 a 1, `BOOLEAN`, ou `CATEGORICAL`.
10. Salve e execute.

Se nada acontecer, verifique três pontos: existe LLM Connection configurada, o filtro encontra observations recentes, e a conta do provedor tem crédito/chave válida.

### Prompt de juiz recomendado

Use rubrica explícita. Exemplo:

```text
Você avalia respostas de uma aplicação de suporte.

Pergunta do usuário:
{{input}}

Resposta da aplicação:
{{output}}

Dê score de 0 a 1:
- 1.0: responde completamente e sem inventar
- 0.5: responde parcialmente
- 0.0: não responde ou inventa informação

Retorne apenas o score e uma justificativa curta.
```

### Experiments e datasets

Datasets servem para testar mudanças antes de produção. Um dataset é uma lista de entradas e respostas esperadas. Um experiment é uma execução do seu pipeline contra esse dataset.

Fluxo recomendado:

1. Crie um dataset `perguntas-carros`.
2. Adicione itens com `input` e `expected_output`.
3. Rode uma versão do prompt como baseline.
4. Rode outra versão como candidata.
5. Compare custo, latência e score médio.

Em abril de 2026, experiments são tratados pelo Langfuse como uma funcionalidade principal do produto, com UI e APIs próprias. Em inglês, isso aparece como **first-class citizen**: quer dizer que o recurso não é improvisado ou secundário; ele é suportado diretamente pela ferramenta.

---

## Módulo 08 — Analytics, dashboards e métricas

### Dashboard padrão

O Langfuse Dashboard mostra em tempo real:

- **Traces:** volume, latência p50/p95/p99, taxa de erro
- **Custo:** total e por modelo, por dia, por usuário
- **Tokens:** input/output, por modelo
- **Scores:** média de avaliações ao longo do tempo
- **Models:** uso por modelo, custo comparativo

### Métricas essenciais para monitorar

| Métrica | O que indica | Ação se fora do normal |
|---------|-------------|----------------------|
| Latência p95 | Experiência do usuário | Otimizar prompt, trocar modelo, cache |
| Custo/trace | Sustentabilidade financeira | Prompt mais curto, modelo mais barato |
| Score médio | Qualidade das respostas | Ajustar prompt, retreinar, human review |
| Taxa de erro | Confiabilidade | Investigar traces com erro |
| Tokens/resposta | Eficiência do prompt | Prompt engineering |

### Filtragem e investigação

No console, você pode filtrar traces por:
- Período, user_id, session_id
- Tags, metadata
- Modelo usado
- Score (ex: "mostre só traces com score < 0.5")
- Latência (ex: "traces > 5s")

### Exportação de dados

- **API pública:** Acesse qualquer dado via REST API
- **ClickHouse direto (self-hosted):** SQL queries no banco de observabilidade
- **Integração com Grafana/Datadog:** Via OpenTelemetry export

---

## Módulo 09 — Produção, escala e segurança

### Checklist de produção

- [ ] SDK v4 (Python) ou v5 (JS/TS) instalado
- [ ] Variáveis de ambiente configuradas (não hardcoded)
- [ ] `propagate_attributes()` implementado com user_id e session_id
- [ ] Debug mode DESLIGADO em produção
- [ ] Filtro de spans OTEL configurado (evitar spans de infra desnecessários)
- [ ] Sampling configurado se volume > 1M traces/mês
- [ ] Data masking ativo para PII (dados pessoais)
- [ ] Evals rodando em produção (pelo menos user feedback)
- [ ] Alertas configurados para degradação de qualidade
- [ ] Backup do PostgreSQL (metadata) configurado

### Filtro de spans — evitar custos desnecessários

O SDK v4 é OpenTelemetry-native. Isso significa que QUALQUER span OTEL da sua aplicação (HTTP, banco, Redis) pode ser capturado. Isso infla custos.

**Use `should_export_span` (recomendado).** O parâmetro antigo `blocked_instrumentation_scopes` ainda funciona mas está deprecated e será removido em versão futura.

```python
from langfuse import Langfuse
from langfuse.span_filter import is_default_export_span

# Bloquear spans de infra que não são relevantes
blocked = {"sqlite", "requests", "urllib3"}

langfuse = Langfuse(
    should_export_span=lambda span: (
        is_default_export_span(span)
        and (
            span.instrumentation_scope is None
            or span.instrumentation_scope.name not in blocked
        )
    )
)
```

**Dica:** Ative `debug=True` temporariamente para ver quais spans estão sendo exportados e quais filtrar.

### Data masking

Configure no dashboard ou via SDK para mascarar dados sensíveis (CPF, telefone, email) antes que sejam persistidos.

### Environments

Langfuse suporta ambientes separados (dev, staging, production) dentro do mesmo projeto. Use tags ou projetos separados para segregar dados.

### Compliance e certificações (Langfuse Cloud)

- SOC 2 Type 2
- ISO 27001
- HIPAA (região dedicada)
- GDPR
- Self-hosted: compliance é responsabilidade sua, mas o Langfuse facilita por rodar 100% no seu VPC

### Performance do SDK

- Todas as requisições são **assíncronas** — latência adicionada à aplicação é quase zero
- Envio em **batch** — não uma chamada HTTP por trace
- Erros no SDK são capturados e logados silenciosamente — nunca quebram sua aplicação

---

## Módulo 10 — Mercado de trabalho e futuro

### Perfis profissionais que usam Langfuse

1. **LLM Engineer / AI Engineer** — Principal usuário. Implementa tracing, evals, prompt management no dia a dia.
2. **MLOps / LLMOps Engineer** — Foca em infra, deploy self-hosted, pipelines de CI/CD com evals.
3. **Product Manager (AI)** — Usa dashboards para métricas de qualidade e custo.
4. **QA Engineer (AI)** — Configura annotation queues e datasets de teste.
5. **Full-stack Developer** — Integra Langfuse em aplicações que usam LLMs.

### O que colocar no currículo

- "Implementação de LLM observability com Langfuse (OpenTelemetry-native)"
- "Prompt management e A/B testing de prompts em produção"
- "Pipeline de evaluation automatizada (LLM-as-a-Judge, custom evals)"
- "Self-hosting de infraestrutura de observabilidade LLM com Docker/Kubernetes"
- "Redução de custo de X% em chamadas LLM via análise de traces"

### Tendências e roadmap (2026-2027)

**O que está acontecendo agora:**
- Aquisição pela ClickHouse — mais investimento, mais engenharia, continuidade garantida
- Experiments como funcionalidade principal com UI e APIs próprias (abril 2026)
- Modelo observation-centric para performance em escala (Fast Preview)
- Langfuse CLI lançado (fevereiro 2026) — operações via terminal
- Expansão global (região Japão e HIPAA lançadas)
- 80+ integrações nativas
- Langfuse AI Skill para coding agents (Claude Code, Cursor, etc.)
- Docs MCP Server — agentes de código consultam docs do Langfuse diretamente

**O que está no roadmap oficial:**
- Melhor UX para debugging de agentes complexos e long-running
- Overhaul das views de comparação de experiments
- Melhoria em comentários para workflows de avaliação qualitativa
- Expansão de capabilities de segurança e guardrails

**Tendências do mercado:**
- Observabilidade LLM está se tornando tão essencial quanto APM (Datadog, New Relic) é para aplicações tradicionais
- OpenTelemetry está se consolidando como padrão para GenAI observability
- Empresas estão passando de "experimentação com IA" para "IA em produção" — o gap é observabilidade
- Ferramentas framework-agnostic (como Langfuse) ganham sobre locked-in (como LangSmith)
- A consolidação do mercado começou — ClickHouse comprando Langfuse é o primeiro grande sinal

### Como se manter atualizado

1. **Changelog oficial:** `https://langfuse.com/changelog` — toda feature nova é documentada aqui
2. **GitHub Releases:** `https://github.com/langfuse/langfuse/releases` — versões da plataforma
3. **Discord:** Comunidade ativa com os fundadores (Marc, Max, Clemens) e equipe respondendo
4. **Mailing list:** Atualizações por email sobre major releases (cadastre-se no site)
5. **Roadmap público:** `https://langfuse.com/docs/roadmap`
6. **Docs MCP Server:** Configure um MCP server que permite coding agents consultarem a documentação do Langfuse (`https://langfuse.com/docs/docs-mcp`)

---

## Glossário Langfuse

| Termo | Definição |
|-------|-----------|
| **Trace** | Unidade raiz de observabilidade. Representa uma requisição completa end-to-end. |
| **Observation** | Qualquer passo dentro de um trace (Span ou Generation). |
| **Span** | Observation genérica — uma operação como busca em banco, chamada de API, processamento. |
| **Generation** | Observation específica de chamada LLM — contém model, input, output, tokens, custo. |
| **Score** | Avaliação numérica, booleana ou categórica atrelada a um trace ou observation. |
| **Session** | Agrupamento de múltiplos traces por session_id. Ex: uma conversa inteira de WhatsApp. |
| **Dataset** | Conjunto de casos de teste (input + expected_output) para avaliação sistemática. |
| **Dataset Run / Experiment** | Execução do seu pipeline contra um dataset. Permite comparar versões. |
| **LLM-as-a-Judge** | Método onde um LLM avalia a qualidade da resposta de outro LLM. |
| **Annotation Queue** | Fila de traces para avaliação humana manual. |
| **Prompt** | Template versionado no Langfuse com variáveis compiláveis. |
| **@observe()** | Decorator Python que automaticamente cria spans/generations. |
| **propagate_attributes()** | Context manager v4 que propaga user_id, session_id, etc. para todas as observations filhas. |
| **OpenTelemetry (OTEL)** | Padrão open-source da CNCF para observabilidade distribuída. Langfuse v3+/SDK v4+ é nativo OTEL. |
| **ClickHouse** | Banco de dados OLAP usado pelo Langfuse para armazenar traces/observations/scores. A empresa ClickHouse adquiriu o Langfuse em 2026. |
| **Instrumentation Scope** | No OTEL, identifica de qual biblioteca/framework um span se originou. Usado para filtrar spans. |
| **Sampling** | Técnica para capturar apenas uma porcentagem dos traces em alto volume. |
| **Data Masking** | Funcionalidade para ocultar dados sensíveis (PII) antes da persistência. |
| **Fast Preview** | Novo modo de UI do Langfuse que é observation-first e mais rápido. Requer SDK v4+. Também chamado de "v4" na documentação. |
| **First-class citizen** | Expressão em inglês para um recurso tratado como parte principal da ferramenta, com suporte direto em UI, API, permissões e documentação. |
| **Langfuse CLI** | Ferramenta de linha de comando (lançada fev 2026) para operações Langfuse via terminal. |
| **Langfuse AI Skill** | Skill instalável em coding agents (Claude Code, Cursor) para que o agente integre Langfuse seguindo best practices automaticamente. |
| **Unit** | Unidade de cobrança no Langfuse Cloud. Cada trace, span ou score conta como 1 unit. |

---

## Mapa de versões e compatibilidade

### Estado atual (abril 2026)

| Componente | Versão atual | Lançamento | Notas |
|-----------|-------------|-----------|-------|
| Langfuse Platform | v3 (v3.171.0) | Evolução contínua | Self-hosted: mesmo código do Cloud. Agora parte da ClickHouse |
| Python SDK | v4 (4.5.1) | Março 2026 | Major rewrite baseado em OTEL. Requer Python ≥ 3.10 |
| JS/TS SDK | v5 | Março 2026 | Modular: @langfuse/tracing + @langfuse/otel + @langfuse/client |
| Python SDK legacy | v3 | 2025 | Docs disponíveis como "legacy", migre para v4 |
| Python SDK legacy | v2 | 2024 | Só patches de segurança, sem features novas |

### Compatibilidade SDK ↔ Platform

| SDK | Platform mínima requerida |
|-----|--------------------------|
| Python v4 | Langfuse ≥ 3.125.0 |
| JS/TS v5 (v4 package) | Langfuse ≥ 3.95.0 |
| Python v3 (legacy) | Langfuse ≥ 3.0.0 |

### Dependências do SDK Python v4

- Python ≥ 3.10 (< 4.0)
- Pydantic v2 (v1 requer shim de compatibilidade `pydantic.v1`)
- OpenTelemetry SDK (instalado automaticamente via: opentelemetry-api, opentelemetry-sdk, opentelemetry-exporter-otlp-proto-http)
- httpx, backoff, packaging, wrapt

### Caminho de migração

```
Python v2 → v3 → v4 (recomendado: pular direto de v2 para v4)
JS/TS v3 → v4 → v5
```

### Breaking changes importantes no v4

1. `update_current_trace()` substituído por `propagate_attributes()`
2. Por padrão, NÃO exporta todos os spans OTEL (só os LLM-relevantes)
3. metadata agora é `dict[str, str]` com valores limitados a 200 caracteres
4. user_id e session_id limitados a 200 caracteres
5. Pydantic v2 obrigatório
6. `dataset.items[].run()` removido — use `dataset.run_experiment()`

---

## Recursos e links oficiais

### Documentação

| Recurso | URL |
|---------|-----|
| Documentação principal | `https://langfuse.com/docs` |
| Get Started (Tracing) | `https://langfuse.com/docs/observability/get-started` |
| SDK Overview | `https://langfuse.com/docs/observability/sdk/overview` |
| Migration v3→v4 Python | `https://langfuse.com/docs/observability/sdk/upgrade-path/python-v3-to-v4` |
| Self-hosting | `https://langfuse.com/self-hosting` |
| Docker Compose | `https://langfuse.com/self-hosting/deployment/docker-compose` |
| Prompt Management | `https://langfuse.com/docs/prompt-management/get-started` |
| Evaluations | `https://langfuse.com/docs/evaluation/overview` |
| Datasets e Experiments | `https://langfuse.com/docs/evaluation/experiments/datasets` |
| OpenTelemetry | `https://langfuse.com/integrations/native/opentelemetry` |
| Integrações (80+) | `https://langfuse.com/integrations` |
| Glossário oficial | `https://langfuse.com/docs/glossary` |
| Fast Preview (v4) | `https://langfuse.com/docs/v4` |
| Pricing | `https://langfuse.com/pricing` |
| Roadmap | `https://langfuse.com/docs/roadmap` |
| Changelog | `https://langfuse.com/changelog` |
| Security & Compliance | `https://langfuse.com/security` |

### Comunidade

| Canal | URL |
|-------|-----|
| GitHub | `https://github.com/langfuse/langfuse` |
| GitHub Discussions | `https://github.com/langfuse/langfuse/discussions` |
| Discord | `https://langfuse.com/discord` |
| Guides e Cookbook | `https://langfuse.com/guides` |
| FAQ | `https://langfuse.com/faq` |
| Handbook (processos internos) | `https://langfuse.com/handbook` |
| Support | `https://langfuse.com/support` |

### Ferramentas complementares

| Ferramenta | Para que serve | Integra com Langfuse |
|-----------|---------------|---------------------|
| LiteLLM | Gateway para múltiplos LLM providers | Sim (nativo OTEL) |
| Promptfoo | Avaliação de prompts em CLI | Sim |
| Ragas | Avaliação de pipelines RAG | Sim |
| OpenLLMetry | Instrumentação OTEL para LLMs | Sim |

---

## Prática final

Depois de copiar e rodar os exemplos funcionais dos módulos anteriores, use estes exercícios para fixar. Eles ficam no final de propósito: primeiro você vê uma implementação pronta, depois pratica.

### Exercício 1: trace com contexto de usuário

Crie um arquivo novo em `src/` que recebe três perguntas diferentes, usa `@observe()`, aplica `propagate_attributes()` com seu próprio `user_id` e gera pelo menos três generations. No dashboard, filtre por esse `user_id` e confirme latência, tokens e custo.

### Exercício 2: nova versão de prompt

No dashboard, abra o prompt `descricao-carro`, crie uma versão `v2` com tom mais vendedor e aplique a label `staging`. Altere temporariamente o código para buscar `label="staging"` e compare o resultado com `production`.

### Exercício 3: score manual e score automático

Rode `src/llm_as_judge_programatico.py` e veja o score gerado. Depois, no dashboard, adicione manualmente uma avaliação humana no mesmo trace e compare os dois scores.

### Exercício 4: dataset pequeno

Crie um dataset `perguntas-carros` com cinco perguntas e respostas esperadas. Rode duas versões do seu prompt contra o dataset e compare custo, latência e qualidade antes de promover a melhor versão.

---

## Changelog do guia

| Data | Versão | Mudanças |
|------|--------|---------|
| Abril 2026 | 1.2 | Removido uso incorreto de `Any` nos exemplos de código. Adicionada seção de integração com Google Gemini (3 abordagens). Adicionado `pyright: ignore` nos imports faltantes. |
| Abril 2026 | 1.1 | Adicionados exemplos funcionais em `src/`, passo a passo de setup, prompt management, LLM-as-a-Judge e prática final. |
| Abril 2026 | 1.0 | Versão inicial. Platform v3.171, Python SDK v4.5.1, JS/TS SDK v5. |

**Critérios para atualização:**
- Nova major version do SDK (v5, v6...)
- Nova major version da plataforma (v4...)
- Breaking change que afeta código existente
- Nova feature que muda significativamente o workflow (ex: experiments virarem funcionalidade principal)
- Mudança relevante no pricing ou modelo de negócio
