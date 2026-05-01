import json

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


@observe(name="responder-com-rag-simulado")
def responder(pergunta: str) -> str:
    contexto = (
        "Langfuse registra traces, observations, custos, tokens, latencia e scores."
    )
    response = client.chat.completions.create(  # type: ignore[call-overload]
        name="resposta-candidata",
        model=modelo_padrao(),
        messages=[
            {
                "role": "system",
                "content": "Responda usando apenas o contexto informado.",
            },
            {
                "role": "user",
                "content": f"Contexto: {contexto}\n\nPergunta: {pergunta}",
            },
        ],
        temperature=0,
    )
    return response.choices[0].message.content or ""


@observe(name="llm-as-a-judge", as_type="evaluator")
def julgar_resposta(pergunta: str, resposta: str) -> dict:
    prompt = f"""
Avalie se a resposta responde bem a pergunta.

Pergunta: {pergunta}
Resposta: {resposta}

Retorne somente JSON valido neste formato:
{{"score": 0.0, "reason": "explicacao curta"}}

Use score entre 0 e 1.
"""
    julgamento = client.chat.completions.create(  # type: ignore[call-overload]
        name="juiz-relevancia",
        model=modelo_padrao(),
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        response_format={"type": "json_object"},
    )
    return json.loads(julgamento.choices[0].message.content or "{}")


@observe(name="fluxo-com-score")
def executar() -> tuple[str, str]:
    trace_id = langfuse.get_current_trace_id() or ""
    with propagate_attributes(
        user_id="aluno-langfuse-judge",
        session_id="aula-llm-as-judge",
        tags=["tutorial", "llm-as-a-judge"],
        metadata={"avaliacao": "programatica"},
    ):
        pergunta = "Para que serve o Langfuse em uma aplicacao com LLM?"
        resposta = responder(pergunta)
        julgamento = julgar_resposta(pergunta, resposta)

        langfuse.score_current_trace(
            name="relevancia-llm-as-judge",
            value=float(julgamento["score"]),
            data_type="NUMERIC",
            comment=julgamento.get("reason", ""),
        )
        return resposta, trace_id


resposta_final, trace_id = executar_seguro(executar)
print(resposta_final)
print(f"Trace ID: {trace_id}")
finalizar_langfuse()
