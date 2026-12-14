# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Current state

The repo is small and has no build, lint, or test tooling yet: no package manifest, no test framework, no README, and no `.claude/settings.json`. Don't assume any of these exist. Check before running a command you haven't seen work here.

## Commands

- Run a script: `python3 <file>.py` (e.g. `python3 test_one.py`)
- Run the hook script manually: it reads a Claude Code hook event as JSON on stdin, e.g.
  `echo '{"tool_input": {"file_path": "x.py"}}' | python3 hooks/lint-edited.py`

There is no lint or test command configured. "Tests" in the root are plain scripts that print messages; they have no assertions.

## Architecture

- `test_one.py`, `test_two.py` — standalone scripts, each printing two fixed messages. No shared code.
- `hooks/lint-edited.py` — a Claude Code hook. It reads the event JSON from stdin, and if `tool_input.file_path` ends in `.py`, prints `Змінений Python-файл: <path>`. Otherwise it exits silently. Despite the name, it does not run a linter. It only runs when wired into a hook config, which this repo doesn't contain yet.
