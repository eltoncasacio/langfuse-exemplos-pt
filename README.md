# Langfuse: Guia Completo em Português 🇧🇷

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Langfuse](https://img.shields.io/badge/Made%20with-Langfuse-blueviolet)](https://langfuse.com)
[![GitHub stars](https://img.shields.io/github/stars/eltoncasacio/langfuse-exemplos-pt?style=social)](https://github.com/eltoncasacio/langfuse-exemplos-pt/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/eltoncasacio/langfuse-exemplos-pt?style=social)](https://github.com/eltoncasacio/langfuse-exemplos-pt/network/members)

Tutorial completo de Langfuse para observabilidade de LLMs com exemplos práticos.

## 🎯 O que é Langfuse?

Langfuse é uma plataforma open-source de observabilidade para aplicações de LLM (Large Language Models).

**Casos de uso:**
- 📊 Rastrear custos e latência de chamadas LLM
- 🐛 Debuggar pipelines de IA
- 📈 Avaliar qualidade de respostas (LLM-as-a-Judge)
- 🔄 Gerenciar prompts de forma centralizada
- 🧪 Experimentação A/B com prompts

## 📚 Conteúdo

- **[Guia Completo](docs/langfuse-guia-completo.md)** (42KB, ~80 páginas)
- **[Agentes](docs/AGENTS.md)** - Guia sobre agentes com Langfuse
- **7 Exemplos Práticos** prontos para rodar
- Setup passo a passo
- Integração com OpenAI

## 🚀 Quick Start

### 1. Instalar dependências

```bash
pip install langfuse openai
```

### 2. Configurar variáveis de ambiente

```bash
cp .env.example .env
# Editar .env com suas chaves
```

### 3. Rodar exemplos

```bash
# Exemplo básico
python exemplos/01-primeiro-trace.py

# LLM as Judge
python exemplos/07-llm-as-judge.py
```

## 📖 Exemplos

| Exemplo | Descrição | Conceitos |
|---------|-----------|-----------|
| `01-primeiro-trace.py` | Rastreamento básico | Traces, generations |
| `02-trace-com-nesting.py` | Traces aninhados | Parent/child spans |
| `03-openai-drop-in.py` | Drop-in replacement | Integração OpenAI |
| `04-observe-decorator.py` | Decorator @observe | Instrumentação |
| `05-prompt-management.py` | Gerenciar prompts | Prompt versioning |
| `06-propagando-atributos.py` | Propagar contexto | Metadata, user_id |
| `07-llm-as-judge.py` | Avaliação com LLM | Scoring, evaluation |

## 📚 Guia Completo

O [guia completo](docs/langfuse-guia-completo.md) cobre:

- ✅ Setup e configuração
- ✅ Rastreamento de traces
- ✅ Prompt management
- ✅ LLM-as-a-Judge
- ✅ Datasets e experimentação
- ✅ Integração com Gemini e Anthropic
- ✅ Troubleshooting

## 🔗 Recursos

- [Documentação Oficial](https://langfuse.com/docs)
- [Langfuse GitHub](https://github.com/langfuse/langfuse)
- [Dashboard Cloud](https://cloud.langfuse.com)

## 📝 Licença

MIT

## 🤝 Contribuições

Contribuições são bem-vindas! Abra uma issue ou PR.
