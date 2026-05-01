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
    ["LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "LANGFUSE_BASE_URL", "OPENAI_API_KEY"]
)

langfuse = get_client()
client = OpenAI()


def processar(pergunta: str) -> str:
    response = client.chat.completions.create(  # type: ignore[call-overload]
        name="processar-pergunta",
        model=modelo_padrao(),
        messages=[
            {"role": "system", "content": "Responda como especialista em venda de carros."},
            {"role": "user", "content": pergunta},
        ],
    )
    return response.choices[0].message.content or ""


@observe()
def meu_pipeline(pergunta: str) -> tuple[str, str]:
    trace_id = langfuse.get_current_trace_id() or ""
    # propagate_attributes é importado de langfuse (não é método do client)
    with propagate_attributes(
        user_id="user-456",
        session_id="sessao-compra-carro",
        tags=["producao", "whatsapp"],
        metadata={"canal": "olx", "vendedor": "joao"},
    ):
        return processar(pergunta), trace_id


resultado, trace_id = executar_seguro(
    lambda: meu_pipeline("O que devo destacar em um anuncio de Honda Civic 2024?")
)
print(resultado)
print(f"Trace ID: {trace_id}")
finalizar_langfuse()
