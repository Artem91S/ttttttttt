"""Application settings read from environment variables and an env file.

The env file defaults to `.env` next to this file; set APP_ENV_FILE to use another one
(for example `.env.test`). A relative APP_ENV_FILE is resolved against this file's folder,
so the result does not depend on the current working directory.

Run `python settings.py` to print the token to the console.
"""

import os
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_ENV_FILE = Path(__file__).resolve().parent / ".env"
ENV_FILE = Path(__file__).resolve().parent / os.environ.get("APP_ENV_FILE", ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    app_token: SecretStr


def main() -> None:
    settings = Settings()
    print(f"APP_TOKEN={settings.app_token.get_secret_value()}")


if __name__ == "__main__":
    main()
