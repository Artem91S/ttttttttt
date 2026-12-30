"""Application settings read from environment variables and the .env file next to this file.

Run `python settings.py` to print the token to the console.
"""

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    app_token: SecretStr


def main() -> None:
    settings = Settings()
    print(f"APP_TOKEN={settings.app_token.get_secret_value()}")


if __name__ == "__main__":
    main()
