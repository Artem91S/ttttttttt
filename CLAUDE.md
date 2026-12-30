# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Rules

- Never read `.env` files (`.env`, `.env.*`, including `.env.example`). They hold secrets and local settings. Do not open them with Read, Grep, cat, or any other tool, and do not print their contents. If a setting's name is needed, take it from `settings.py` or the README instead.

## Current state

The repo has no package manifest. Tooling is configured in `pyproject.toml` (pytest, ruff, mypy). There is no README. The hook is wired in `.claude/settings.json`. Dev tools live in a local `.venv/` (git-ignored).

## Commands

Setup (once):
- `python3 -m venv .venv && .venv/bin/pip install pytest ruff mypy`

Checks:
- Tests: `.venv/bin/pytest`
- Lint: `.venv/bin/ruff check .`
- Format check: `.venv/bin/ruff format --check .`
- Types: `.venv/bin/mypy`

Other:
- Run a script: `python3 <file>.py` (e.g. `python3 test_one.py`)
- Run the hook manually: it reads a Claude Code hook event as JSON on stdin, e.g.
  `echo '{"tool_input": {"file_path": "x.py"}}' | python3 .claude/hooks/lint-edited.py`

## Тести

- Запускай `pytest` з кореня проєкту, не `pytest .`
- Тести використовують `.env.test`. Файл `.env` заблоковано навмисно: не читай його й не пропонуй зняти блокування.

## Architecture

- `test_one.py`, `test_two.py` — standalone scripts, each printing fixed messages. No shared code. Not collected by pytest (`testpaths = ["tests"]`).
- `.claude/hooks/lint-edited.py` — a Claude Code `PostToolUse` hook (matcher `Edit|Write`, see `.claude/settings.json`). It reads the event JSON from stdin. If `tool_input.file_path` ends in `.py`, it prints a JSON line `{"systemMessage": "Змінений Python-файл: <path>"}`. Otherwise it exits silently. It does not run a linter.
- `tests/test_lint_edited_hook.py` — pytest tests that run the hook as a subprocess and check its stdout and exit code.
- `mypy` runs in strict mode on `tests/`, `test_one.py`, `test_two.py`, `.claude/hooks/`, and `.claude/skills/init_project/scripts/`.
- `calculator.py` + `tests/test_calculator.py` — sample module for mutation testing. Config is in `[tool.mutmut]`.
- `.claude/skills/init_project/` — skill `/init_project` that creates a new FastAPI project. `scripts/scaffold.py` is stdlib-only and renders `templates/{common,sync|async,postgres|mssql}/`. Every template file ends in `.tmpl`, so this repo's ruff and mypy never see them. Placeholders are `__PROJECT_NAME__`, `__DB_DEPS__`, `__DATABASE_URL__`. To change the generated project, edit the template, not the output.
- `tests/test_scaffold.py` — generates all four variants into `tmp_path` and checks the result. After a template change, run `pytest tests/test_scaffold.py`.
- `.claude/skills/mutate/` — skill for mutation testing one function (uses mutmut).
- `settings.py` — reads `APP_TOKEN` from the environment or from an env file. The env file is `.env` next to the file by default; set `APP_ENV_FILE` to use another one (a relative path is resolved against the file's folder, e.g. `.env.test`, which the tests use). `python settings.py` prints the token. `.env` is git-ignored; `.env.example` is the committed template. `tests/test_settings.py` covers it.
