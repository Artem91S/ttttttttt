from pathlib import Path

import pytest

from settings import Settings

TEST_ENV_FILE = Path(__file__).resolve().parent.parent / ".env.test"


@pytest.fixture(autouse=True)
def use_test_env_file(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every Settings() in tests read .env.test instead of .env."""
    monkeypatch.setitem(Settings.model_config, "env_file", TEST_ENV_FILE)
