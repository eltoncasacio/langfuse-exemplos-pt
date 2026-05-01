from langfuse import get_client, observe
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


langfuse = get_client()
client = OpenAI()


def preparar_prompt():
    langfuse.create_prompt(
        name="descricao-carro",
        prompt="Você é um vendedor. Descreva o {{modelo}} (preço: {{preco}}, km: {{km}}).",
        type="text",
        labels=["production"],
    )
    return langfuse.get_prompt("descricao-carro")


prompt = executar_seguro(preparar_prompt)
prompt_compilado = prompt.compile(modelo="Honda Civic 2024", preco="R$ 135.000", km="0")


@observe(name="usar-prompt-gerenciado")
def gerar_descricao() -> str:
    response = client.chat.completions.create(  # type: ignore[call-overload]
        name="descricao-carro-com-prompt",
        model=modelo_padrao(),
        messages=[{"role": "user", "content": prompt_compilado}],
        metadata={"prompt_name": prompt.name, "prompt_version": str(prompt.version)},
    )
    return response.choices[0].message.content or ""


print(executar_seguro(gerar_descricao))
finalizar_langfuse()
