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

client = OpenAI()
langfuse = get_client()


@observe(name="responder-pergunta")
def responder_pergunta(pergunta: str) -> tuple[str, str]:
    trace_id = langfuse.get_current_trace_id() or ""
    with propagate_attributes(
        user_id="usuario-demo-001",
        session_id="sessao-primeiro-teste",
        tags=["tutorial", "observe"],
        metadata={"origem": "src/observe_decorator.py"},
    ):
        response = client.chat.completions.create(  # type: ignore[call-overload]
            name="resposta-openai",
            model=modelo_padrao(),
            messages=[
                {"role": "system", "content": "Responda em portugues, de forma curta."},
                {"role": "user", "content": pergunta},
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content or "", trace_id


resultado, trace_id = executar_seguro(
    lambda: responder_pergunta("Qual o melhor carro popular em 2026?")
)
print(resultado)
print(f"Trace ID: {trace_id}")
finalizar_langfuse()
