"""Tests for the PostToolUse hook .claude/hooks/lint-edited.py.

The hook runs its logic at module level, so it is exercised as a subprocess,
the same way Claude Code runs it: the event JSON goes to stdin.
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "lint-edited.py"


def run_hook(event: Any) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(event),
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("file_path", ["x.py", "src/app/main.py", "/abs/path/tool.py"])
def test_python_file_produces_system_message(file_path: str) -> None:
    result = run_hook({"tool_input": {"file_path": file_path}})

    assert result.returncode == 0
    assert json.loads(result.stdout) == {
        "systemMessage": f"Змінений Python-файл: {file_path}",
    }


def test_system_message_keeps_cyrillic_unescaped() -> None:
    result = run_hook({"tool_input": {"file_path": "тест.py"}})

    assert "Змінений Python-файл: тест.py" in result.stdout
    assert "\\u" not in result.stdout


@pytest.mark.parametrize("file_path", ["notes.txt", "module.pyc", "backup.py.bak", "script.pyw"])
def test_non_python_file_is_silent(file_path: str) -> None:
    result = run_hook({"tool_input": {"file_path": file_path}})

    assert result.returncode == 0
    assert result.stdout == ""


@pytest.mark.parametrize(
    "event",
    [
        {"tool_input": {}},
        {"tool_input": {"file_path": None}},
        {"tool_input": {"file_path": ""}},
        {},
    ],
)
def test_missing_or_empty_file_path_is_silent(event: dict[str, Any]) -> None:
    result = run_hook(event)

    assert result.returncode == 0
    assert result.stdout == ""
