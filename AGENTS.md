# Cursor Cloud — social-content-ai-assistant

## Cursor Cloud specific instructions

- **Venv:** `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
- **Env:** `cp .env.example .env` with valid `OPENAI_API_KEY` and optional `OPENAI_MODEL` (default `gpt-4o-mini`).
- **Run:** `.venv/bin/python prototype/prompt_runner.py` — interactive stdin for niche/platform/goal/topic/format/tone. Output appends to `prototype/sample_outputs.md`.
- **Knowledge load** works without API; generation requires OpenAI.
- **Lint/tests:** none; see `docs/test_cases.md` for manual scenarios.

## Multi-repo workspace

Sibling projects under `/agent/repos/`.
