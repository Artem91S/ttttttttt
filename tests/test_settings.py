from pathlib import Path

import pytest
from pydantic import ValidationError

from settings import Settings

TEST_ENV_FILE = Path(__file__).resolve().parent.parent / ".env.test"


def test_token_is_read_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_TOKEN", "from-env")
    assert Settings().app_token.get_secret_value() == "from-env"


def test_token_is_read_from_test_env_file(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_TOKEN", raising=False)
    settings = Settings(_env_file=TEST_ENV_FILE)
    assert settings.app_token.get_secret_value() == "test-token-from-env-test"


def test_missing_token_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_TOKEN", raising=False)
    with pytest.raises(ValidationError, match="app_token"):
        Settings(_env_file=None)


def test_token_is_hidden_in_repr(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_TOKEN", "super-secret-value")
    assert "super-secret-value" not in repr(Settings())
