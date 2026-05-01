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

completion = executar_seguro(
    lambda: client.chat.completions.create(  # type: ignore[call-overload]
        name="descricao-carro",
        model=modelo_padrao(),
        messages=[
            {"role": "system", "content": "Voce e um vendedor de carros experiente."},
            {"role": "user", "content": "Descreva o Honda Civic 2024 para um cliente."},
        ],
        metadata={"canal": "olx", "vendedor": "joao"},
    )
)

print(completion.choices[0].message.content)
finalizar_langfuse()
