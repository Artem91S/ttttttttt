"""Create a new FastAPI project from the init_project templates.

Standard library only. Usage:
    python3 scaffold.py <name> <target> --db postgres|mssql --mode sync|async

Layers are applied in order: common, then the run mode, then the database.
A file may come from only one layer; a clash is an error, not an overwrite.
Every template ends with ".tmpl", which is stripped on output.
"""

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
TEMPLATES = SKILL_DIR / "templates"
TEMPLATE_SUFFIX = ".tmpl"
NAME_PATTERN = re.compile(r"[a-z][a-z0-9-]{1,62}")
LEFTOVER_PATTERN = re.compile(r"__[A-Z][A-Z0-9_]*__")
DB_CHOICES = ("postgres", "mssql")
MODE_CHOICES = ("sync", "async")

POSTGRES_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/app"
MSSQL_PASSWORD = "YourStrong!Passw0rd"
MSSQL_QUERY = "driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"


@dataclass(frozen=True)
class Profile:
    db_deps: tuple[str, ...]
    database_url: str


PROFILES: dict[tuple[str, str], Profile] = {
    ("postgres", "sync"): Profile(
        db_deps=("sqlalchemy", "psycopg[binary]"),
        database_url=POSTGRES_URL,
    ),
    ("postgres", "async"): Profile(
        db_deps=("sqlalchemy[asyncio]", "psycopg[binary]"),
        database_url=POSTGRES_URL,
    ),
    ("mssql", "sync"): Profile(
        db_deps=("sqlalchemy", "pyodbc"),
        database_url=f"mssql+pyodbc://sa:{MSSQL_PASSWORD}@localhost:1433/app?{MSSQL_QUERY}",
    ),
    ("mssql", "async"): Profile(
        db_deps=("sqlalchemy[asyncio]", "aioodbc"),
        database_url=f"mssql+aioodbc://sa:{MSSQL_PASSWORD}@localhost:1433/app?{MSSQL_QUERY}",
    ),
}


class ScaffoldError(Exception):
    """The project cannot be created as requested."""


def render(text: str, name: str, profile: Profile) -> str:
    replacements = {
        "__PROJECT_NAME__": name,
        "__DB_DEPS__": "\n".join(profile.db_deps),
        "__DATABASE_URL__": profile.database_url,
    }
    for token, value in replacements.items():
        text = text.replace(token, value)
    leftover = LEFTOVER_PATTERN.search(text)
    if leftover is not None:
        raise ScaffoldError(f"unknown placeholder {leftover.group()} in template")
    return text


def collect(layer: Path, name: str, profile: Profile) -> dict[Path, tuple[Path, str]]:
    """Map each output path to (template path, rendered content) for one layer."""
    files: dict[Path, tuple[Path, str]] = {}
    for source in sorted(layer.rglob("*")):
        if not source.is_file():
            continue
        if source.suffix != TEMPLATE_SUFFIX:
            raise ScaffoldError(f"template without {TEMPLATE_SUFFIX} suffix: {source}")
        destination = source.relative_to(layer).with_suffix("")
        text = render(source.read_text(encoding="utf-8"), name, profile)
        files[destination] = (source, text)
    return files


def scaffold(name: str, target: Path, db: str, mode: str) -> list[Path]:
    """Render all layers for (db, mode) and write them to target. Returns created files."""
    if NAME_PATTERN.fullmatch(name) is None:
        raise ScaffoldError(
            "project name must start with a letter and use only a-z, 0-9 and '-' (max 63 chars)"
        )
    if db not in DB_CHOICES:
        raise ScaffoldError(f"--db must be one of {DB_CHOICES}, got {db!r}")
    if mode not in MODE_CHOICES:
        raise ScaffoldError(f"--mode must be one of {MODE_CHOICES}, got {mode!r}")

    target = target.expanduser().resolve()
    if target.exists():
        if not target.is_dir():
            raise ScaffoldError(f"{target} exists and is not a directory")
        if any(target.iterdir()):
            raise ScaffoldError(f"{target} is not empty; choose a new folder")

    profile = PROFILES[(db, mode)]
    rendered: dict[Path, tuple[Path, str]] = {}
    for layer in (TEMPLATES / "common", TEMPLATES / mode, TEMPLATES / db):
        for destination, (source, text) in collect(layer, name, profile).items():
            if destination in rendered:
                other_source, _ = rendered[destination]
                raise ScaffoldError(
                    f"{destination} is provided by both {other_source} and {source}"
                )
            rendered[destination] = (source, text)

    created: list[Path] = []
    for destination, (_, text) in sorted(rendered.items()):
        path = target / destination
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        created.append(path)
    return created


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a FastAPI project from templates.")
    parser.add_argument("name", help="project name: a-z, 0-9, '-'")
    parser.add_argument("target", type=Path, help="folder to create (must be empty or absent)")
    parser.add_argument("--db", choices=DB_CHOICES, required=True)
    parser.add_argument("--mode", choices=MODE_CHOICES, required=True)
    args = parser.parse_args(argv)
    try:
        created = scaffold(args.name, args.target, args.db, args.mode)
    except ScaffoldError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for path in created:
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
