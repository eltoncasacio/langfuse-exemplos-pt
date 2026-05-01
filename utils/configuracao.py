from __future__ import annotations

import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT_DIR / ".env"


def carregar_env() -> None:
    """Carrega um .env simples sem depender de python-dotenv."""
    if not ENV_FILE.exists():
        return

    for raw_line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key.strip(), value)


def exigir_variaveis(nomes: list[str]) -> None:
    faltando = [nome for nome in nomes if not os.getenv(nome)]
    if not faltando:
        return

    variaveis = ", ".join(faltando)
    raise RuntimeError(
        f"Variaveis obrigatorias ausentes: {variaveis}. "
        "Configure no arquivo .env da raiz do projeto."
    )


def modelo_padrao() -> str:
    return os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def finalizar_langfuse() -> None:
    from langfuse import get_client

    get_client().flush()


def executar_seguro(func):
    try:
        return func()
    except Exception as exc:
        print("Erro ao chamar OpenAI ou Langfuse.")
        print(
            "Verifique OPENAI_API_KEY, creditos do provedor, rede e LANGFUSE_BASE_URL."
        )
        print(f"Detalhe: {exc}")
        raise SystemExit(1) from exc
