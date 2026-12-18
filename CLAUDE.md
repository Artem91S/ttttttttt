# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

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

## Architecture

- `test_one.py`, `test_two.py` — standalone scripts, each printing fixed messages. No shared code. Not collected by pytest (`testpaths = ["tests"]`).
- `.claude/hooks/lint-edited.py` — a Claude Code `PostToolUse` hook (matcher `Edit|Write`, see `.claude/settings.json`). It reads the event JSON from stdin. If `tool_input.file_path` ends in `.py`, it prints a JSON line `{"systemMessage": "Змінений Python-файл: <path>"}`. Otherwise it exits silently. It does not run a linter.
- `tests/test_lint_edited_hook.py` — pytest tests that run the hook as a subprocess and check its stdout and exit code.
- `mypy` runs in strict mode on `tests/`, `test_one.py`, `test_two.py`, and `.claude/hooks/`.
