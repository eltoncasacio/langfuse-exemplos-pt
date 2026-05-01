from langfuse import get_client, observe, propagate_attributes
from langfuse.openai import OpenAI  # pyright: ignore[reportPrivateImportUsage]

from configuracao import (
    carregar_env,
    executar_seguro,
    exigir_variaveis,
    finalizar_langfuse,
    modelo_padrao,
)

carregar_env()
exigir_variaveis(
    [
        "LANGFUSE_PUBLIC_KEY",
        "LANGFUSE_SECRET_KEY",
        "LANGFUSE_BASE_URL",
        "OPENAI_API_KEY",
    ]
)

client = OpenAI()
langfuse = get_client()


@observe(name="chamar-gpt")
def chamar_gpt(mensagem: str) -> str:
    response = client.chat.completions.create(  # type: ignore[call-overload]
        name="geracao-resposta-final",
        model=modelo_padrao(),
        messages=[
            {"role": "system", "content": "Responda de forma util e objetiva."},
            {"role": "user", "content": mensagem},
        ],
    )
    return response.choices[0].message.content or ""


@observe()
def buscar_contexto(pergunta: str) -> str:
    # Simula busca em banco/RAG
    return "O Honda Civic 2024 tem motor 2.0 turbo..."


@observe()
def pipeline_completo(pergunta: str) -> tuple[str, str]:
    trace_id = langfuse.get_current_trace_id() or ""
    with propagate_attributes(
        user_id="usuario-demo-002",
        session_id="sessao-nesting",
        tags=["tutorial", "nesting"],
        metadata={"arquivo": "trace_geracao_llm_nesting.py"},
    ):
        contexto = buscar_contexto(pergunta)
        resposta = chamar_gpt(f"Contexto: {contexto}\n\nPergunta: {pergunta}")
        return resposta, trace_id


resultado, trace_id = executar_seguro(
    lambda: pipeline_completo("Vale a pena comprar um Honda Civic 2024?")
)
print(resultado)
print(f"Trace ID: {trace_id}")
finalizar_langfuse()
