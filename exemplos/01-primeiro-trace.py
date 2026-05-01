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


@observe(name="pipeline-comparacao-carros")
def gerar_tres_respostas(perguntas: list[str]) -> tuple[list[str], str]:
    trace_id = langfuse.get_current_trace_id() or ""
    with propagate_attributes(
        user_id="aluno-langfuse-001",
        session_id="aula-primeiro-trace",
        tags=["tutorial", "primeiro-trace", "openai"],
        metadata={"canal": "terminal", "objetivo": "gerar 3 chamadas OpenAI"},
    ):
        respostas = []
        for indice, pergunta in enumerate(perguntas, start=1):
            response = client.chat.completions.create(  # type: ignore[call-overload]
                name=f"chamada-openai-{indice}",
                model=modelo_padrao(),
                messages=[
                    {
                        "role": "system",
                        "content": "Responda em portugues do Brasil, em no maximo 3 frases.",
                    },
                    {"role": "user", "content": pergunta},
                ],
                temperature=0.2,
                metadata={"pergunta_indice": str(indice)},
            )
            respostas.append(response.choices[0].message.content or "")

        return respostas, trace_id


perguntas_demo = [
    "Explique o que e um trace no Langfuse.",
    "Explique onde vejo tokens usados e custo no dashboard do Langfuse.",
    "Explique quando usar Prompt Management no Langfuse.",
]

respostas_demo, trace_id = executar_seguro(lambda: gerar_tres_respostas(perguntas_demo))

for numero, resposta in enumerate(respostas_demo, start=1):
    print(f"\nResposta {numero}\n{resposta}")

print(f"\nTrace ID: {trace_id}")
finalizar_langfuse()
