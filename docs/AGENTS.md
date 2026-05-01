# Repository Guidelines

## Project Structure & Module Organization
- `src/` contains the runnable Python examples.
- `src/openai_drop_in.py` shows the Langfuse OpenAI wrapper.
- `src/observe_decorator.py` demonstrates `@observe()`.
- `src/propagando_atributo.py` shows attribute propagation.
- `src/trace_geracao_llm_nesting.py` combines nested spans and generations.
- `langfuse-guia-completo.md` is the long-form study guide and reference document.

## Build, Test, and Development Commands
- There is no committed build system or test runner in this checkout.
- Run an example directly with Python, for example:
  - `python3 src/openai_drop_in.py`
  - `python3 src/trace_geracao_llm_nesting.py`
- Before running Langfuse examples, set the expected environment variables in `.env` or your shell, such as `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_HOST`.

## Coding Style & Naming Conventions
- Use standard Python 3 formatting: 4-space indentation, `snake_case` for functions and variables, and `UpperCamelCase` only for classes.
- Keep examples short and explicit; prefer one concept per file.
- Match the existing Portuguese naming in example scripts when editing user-facing sample code.
- Keep imports grouped at the top and avoid unnecessary helper layers in demo files.

## Testing Guidelines
- No automated test framework is configured here.
- If you add tests, place them under `tests/` and name them `test_*.py`.
- Prefer small, focused assertions that verify the Langfuse integration or example behavior.

## Commit & Pull Request Guidelines
- This checkout does not include Git history, so there is no repository-specific commit convention to follow.
- Use clear imperative commit messages, for example: `Add nested trace example`.
- For pull requests, include a short summary, the files changed, and any runtime notes or screenshots if the example output changes.

## Security & Configuration Tips
- Never commit API keys, secrets, or `.env` contents.
- When sharing examples, redact private project identifiers and host URLs if they are environment-specific.
