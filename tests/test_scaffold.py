import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / ".claude"
    / "skills"
    / "init_project"
    / "scripts"
    / "scaffold.py"
)
COMBOS = [("postgres", "sync"), ("postgres", "async"), ("mssql", "sync"), ("mssql", "async")]
EXPECTED_FILES = [
    "app/main.py",
    "app/db/session.py",
    "app/modules/items/rules.py",
    "app/modules/items/service.py",
    "tests/integration/conftest.py",
    "tests/unit/test_rules.py",
    ".github/workflows/ci.yml",
    ".env.example",
    ".claude/skills/mutate/SKILL.md",
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    "CLAUDE.md",
    "README.md",
]


@pytest.fixture(scope="module")
def scaffold() -> ModuleType:
    spec = importlib.util.spec_from_file_location("scaffold", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(root: Path, relative: str) -> str:
    return (root / relative).read_text(encoding="utf-8")


@pytest.mark.parametrize(("db", "mode"), COMBOS)
def test_generates_complete_project(
    scaffold: ModuleType, tmp_path: Path, db: str, mode: str
) -> None:
    target = tmp_path / "proj"
    created = scaffold.scaffold("demo-api", target, db, mode)

    relative = {path.relative_to(target).as_posix() for path in created}
    assert set(EXPECTED_FILES) <= relative
    assert not any(path.suffix == ".tmpl" for path in created)
    for path in created:
        text = path.read_text(encoding="utf-8")
        assert "__PROJECT_NAME__" not in text
        assert "__DB_DEPS__" not in text
        assert "__DATABASE_URL__" not in text
        if path.suffix == ".py":
            compile(text, str(path), "exec")


@pytest.mark.parametrize(("db", "mode"), COMBOS)
def test_project_name_is_used(scaffold: ModuleType, tmp_path: Path, db: str, mode: str) -> None:
    target = tmp_path / "proj"
    scaffold.scaffold("demo-api", target, db, mode)
    assert 'name = "demo-api"' in read(target, "pyproject.toml")
    assert 'title="demo-api"' in read(target, "app/main.py")


def test_sync_uses_plain_session(scaffold: ModuleType, tmp_path: Path) -> None:
    target = tmp_path / "proj"
    scaffold.scaffold("demo-api", target, "postgres", "sync")
    session = read(target, "app/db/session.py")
    assert "create_engine(" in session
    assert "async def" not in session
    assert "AsyncSession" not in session


def test_async_uses_async_session(scaffold: ModuleType, tmp_path: Path) -> None:
    target = tmp_path / "proj"
    scaffold.scaffold("demo-api", target, "postgres", "async")
    session = read(target, "app/db/session.py")
    assert "create_async_engine(" in session
    assert "AsyncSession" in session


@pytest.mark.parametrize(
    ("db", "mode", "driver", "other"),
    [
        ("postgres", "sync", "psycopg[binary]", "sqlalchemy[asyncio]"),
        ("postgres", "async", "sqlalchemy[asyncio]", "pyodbc"),
        ("mssql", "sync", "pyodbc", "aioodbc"),
        ("mssql", "async", "aioodbc", "psycopg"),
    ],
)
def test_requirements_match_database_and_mode(
    scaffold: ModuleType, tmp_path: Path, db: str, mode: str, driver: str, other: str
) -> None:
    target = tmp_path / "proj"
    scaffold.scaffold("demo-api", target, db, mode)
    requirements = read(target, "requirements.txt")
    assert driver in requirements
    assert other not in requirements


def test_rejects_non_empty_target(scaffold: ModuleType, tmp_path: Path) -> None:
    target = tmp_path / "proj"
    target.mkdir()
    (target / "existing.txt").write_text("keep me", encoding="utf-8")
    with pytest.raises(scaffold.ScaffoldError, match="is not empty"):
        scaffold.scaffold("demo-api", target, "postgres", "sync")
    assert (target / "existing.txt").read_text(encoding="utf-8") == "keep me"


@pytest.mark.parametrize("name", ["Demo", "1api", "demo_api", "", "demo api"])
def test_rejects_invalid_name(scaffold: ModuleType, tmp_path: Path, name: str) -> None:
    with pytest.raises(scaffold.ScaffoldError, match="project name"):
        scaffold.scaffold(name, tmp_path / "proj", "postgres", "sync")


def test_rejects_unknown_database(scaffold: ModuleType, tmp_path: Path) -> None:
    with pytest.raises(scaffold.ScaffoldError, match="--db must be one of"):
        scaffold.scaffold("demo-api", tmp_path / "proj", "oracle", "sync")


def test_main_returns_error_code(scaffold: ModuleType, tmp_path: Path) -> None:
    assert (
        scaffold.main(["Bad Name", str(tmp_path / "proj"), "--db", "postgres", "--mode", "sync"])
        == 1
    )
