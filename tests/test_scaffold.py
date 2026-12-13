import json
import re
import socket
import subprocess
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

import pytest
from pytest_socket import SocketBlockedError

from python_standards import scaffold


def generate(destination: Path, *arguments: str) -> int:
    return scaffold.main(["--destination", str(destination), *arguments])


def test_scaffold_generates_installable_project(tmp_path: Path) -> None:
    assert (
        generate(
            tmp_path,
            "--name",
            "river-gauge",
            "--python",
            "3.13",
            "--description",
            "Measure the river level.",
        )
        == 0
    )
    project = tmp_path / "river-gauge"
    assert {
        path.relative_to(project).as_posix()
        for path in project.rglob("*")
        if path.is_file()
    } == {
        "pyproject.toml",
        ".gitattributes",
        ".gitignore",
        ".python-version",
        ".github/workflows/ci.yml",
        ".github/workflows/repository-standards.yml",
        ".claude/settings.json",
        ".codex/config.toml",
        "src/river_gauge/__init__.py",
        "src/river_gauge/py.typed",
        "tests/test_import.py",
        "AGENTS.md",
        "CLAUDE.md",
    }
    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    plugin = "python@tjentic"
    claude = json.loads((project / ".claude/settings.json").read_text(encoding="utf-8"))
    assert claude["enabledPlugins"] == {plugin: True}
    assert claude["extraKnownMarketplaces"] == {
        "tjentic": {
            "source": {"source": "github", "repo": "tommystandards/marketplace"}
        }
    }
    codex = tomllib.loads((project / ".codex/config.toml").read_text(encoding="utf-8"))
    assert codex["plugins"] == {plugin: {"enabled": True}}
    assert codex["marketplaces"] == {
        "tjentic": {
            "source_type": "git",
            "source": "https://github.com/tommystandards/marketplace.git",
        }
    }
    assert metadata["project"] == {
        "name": "river-gauge",
        "version": "0.1.0",
        "requires-python": ">=3.13",
        "description": "Measure the river level.",
        "dependencies": [],
    }
    assert metadata["build-system"]["build-backend"] == "uv_build"
    assert {
        re.split("[<>=]", spec)[0] for spec in metadata["dependency-groups"]["dev"]
    } == {
        "ruff",
        "mypy",
        "pytest",
        "pytest-socket",
    }
    assert metadata["tool"]["mypy"]["strict"]
    assert metadata["tool"]["pytest"]["strict"]
    policy = tomllib.loads(
        (Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    )
    # Generated libraries use the shared tooling policy for their own source layout.
    policy["tool"]["mypy"]["files"] = ["src", "tests"]
    policy["tool"]["pytest"]["testpaths"] = ["tests"]
    for tool in ("ruff", "mypy", "pytest"):
        assert metadata["tool"][tool] == policy["tool"][tool]
    claude = project / "CLAUDE.md"
    assert not claude.is_symlink()
    assert claude.read_bytes() == b"@AGENTS.md\n"
    assert (project / ".python-version").read_text(encoding="utf-8") == "3.13\n"
    assert (project / "src/river_gauge/__init__.py").read_bytes() == b""
    assert "Measure the river level." in (project / "AGENTS.md").read_text(
        encoding="utf-8"
    )
    for path in project.rglob("*"):
        if path.is_file():
            content = path.read_bytes()
            assert b"\r" not in content
            assert re.search(rb"__[A-Z_]+__", content) is None


def test_scaffold_select_adds_a_plugin_by_name_to_files_and_ci(tmp_path: Path) -> None:
    assert generate(tmp_path, "--name", "teacher", "--select", "learning") == 0
    project = tmp_path / "teacher"
    claude = json.loads((project / ".claude/settings.json").read_text(encoding="utf-8"))
    assert claude["enabledPlugins"] == {
        "python@tjentic": True,
        "learning@tjentic": True,
    }
    workflow = (project / ".github/workflows/repository-standards.yml").read_text(
        encoding="utf-8"
    )
    assert "select: learning" in workflow


def test_scaffold_reports_an_unknown_plugin_name(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert generate(tmp_path, "--name", "lost", "--select", "nonsuch") == 1
    assert "Unknown plugins: nonsuch" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


def test_scaffold_reports_an_unreachable_marketplace(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    missing = (tmp_path / "missing").as_uri()
    monkeypatch.setenv("GIT_CONFIG_KEY_0", f"url.{missing}.insteadOf")
    assert generate(tmp_path, "--name", "offline") == 1
    assert "Cannot fetch" in capsys.readouterr().err


def test_scaffold_uses_current_minor_and_omits_absent_description(
    tmp_path: Path,
) -> None:
    assert generate(tmp_path, "--name", "plain_project") == 0
    project = tmp_path / "plain_project"
    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    assert metadata["project"]["requires-python"] == f">={version}"
    assert "description" not in metadata["project"]
    assert "\n\n\n" not in (project / "AGENTS.md").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "arguments",
    [
        ["--name", "class"],
        ["--name", "json"],
        ["--name", "tests"],
        ["--name", "Bad_Name"],
        ["--name", "../outside"],
        ["--name", "quoted", "--description", 'say "hi"'],
        ["--name", "split", "--description", "line\rbreak"],
        ["--name", "old", "--python", "3.11"],
        ["--name", "loose", "--python", "3"],
    ],
)
def test_scaffold_rejects_invalid_inputs(tmp_path: Path, arguments: list[str]) -> None:
    assert generate(tmp_path, *arguments) == 1
    assert list(tmp_path.iterdir()) == []


def test_scaffold_dry_run_lists_all_files_without_writing(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert generate(tmp_path, "--name", "preview", "--dry-run") == 0
    expected = set(capsys.readouterr().out.splitlines())
    assert list(tmp_path.iterdir()) == []
    assert generate(tmp_path, "--name", "preview") == 0
    assert expected == {str(path) for path in tmp_path.rglob("*") if path.is_file()}


def test_scaffold_refuses_existing_tree_and_missing_parent(tmp_path: Path) -> None:
    project = tmp_path / "adopted"
    project.mkdir()
    (project / "mine").write_bytes(b"existing work")
    assert generate(tmp_path, "--name", "adopted") == 1
    assert [p.name for p in project.iterdir()] == ["mine"]
    assert (project / "mine").read_bytes() == b"existing work"
    assert generate(tmp_path / "missing", "--name", "empty") == 1
    assert not (tmp_path / "missing").exists()


def test_scaffold_write_failure_leaves_destination_ready_to_retry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    write_text = Path.write_text

    def refuse_claude(
        path: Path, data: str, encoding: str | None = None, newline: str | None = None
    ) -> int:
        if path.name == "CLAUDE.md":
            raise OSError("disk full")
        return write_text(path, data, encoding=encoding, newline=newline)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "write_text", refuse_claude)
        assert generate(tmp_path, "--name", "retry") == 1
    assert list(tmp_path.iterdir()) == []
    assert generate(tmp_path, "--name", "retry") == 0


def test_scaffold_concurrent_creates_publish_once(tmp_path: Path) -> None:
    start = Barrier(2)

    def new_project() -> int:
        start.wait(timeout=10)
        return generate(tmp_path, "--name", "simultaneous")

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(new_project) for _ in range(2)]
        assert sorted(result.result(timeout=15) for result in results) == [0, 1]
    assert [path.name for path in tmp_path.iterdir()] == ["simultaneous"]
    assert (tmp_path / "simultaneous/CLAUDE.md").read_bytes() == b"@AGENTS.md\n"


@pytest.fixture
def generated_config(tmp_path: Path) -> Path:
    assert generate(tmp_path, "--name", "toolchain-project") == 0
    return tmp_path / "toolchain-project" / "pyproject.toml"


@pytest.mark.parametrize(
    ("rule", "source"),
    (
        ("PGH004", "value = 1  # noqa\n"),
        ("ANN401", "from typing import Any\ndef read() -> Any:\n    return None\n"),
        (
            "G004",
            (
                "import logging\n"
                "log = logging.getLogger(__name__)\n"
                "log.info(f'value {1}')\n"
            ),
        ),
        ("PLW1514", "stream = open('data.txt')\n"),
        ("LOG002", "import logging\nlogging.getLogger(__file__)\n"),
        ("LOG015", "import logging\nlogging.info('message')\n"),
        ("PLC2701", "from example._internal import value\n"),
        ("ICN001", "import numpy\n"),
        ("TID251", "import sys\nsys.path.append('other-checkout')\n"),
        (
            "TRY300",
            "def parse(text):\n    try:\n        value = int(text)\n"
            "        return value\n    except ValueError:\n        return 0\n",
        ),
        ("PT009", "def test_value(self):\n    self.assertEqual(1, 1)\n"),
        (
            "PT011",
            (
                "import pytest\n"
                "def test_value():\n"
                "    with pytest.raises(ValueError):\n"
                "        int('x')\n"
            ),
        ),
        (
            "PT006",
            (
                "import pytest\n"
                "@pytest.mark.parametrize('first,second', [(1, 2)])\n"
                "def test_value(first, second):\n"
                "    assert first < second\n"
            ),
        ),
        ("PLR6301", "class Example:\n    def value(self) -> int:\n        return 1\n"),
    ),
)
def test_configured_lint_reports_rule(
    tmp_path: Path, generated_config: Path, rule: str, source: str
) -> None:
    script = tmp_path / "example.py"
    script.write_text(source, encoding="utf-8")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "ruff",
            "check",
            "--config",
            str(generated_config),
            "--output-format",
            "json",
            str(script),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=30,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    assert rule in {item["code"] for item in json.loads(result.stdout)}, result.stdout


@pytest.mark.parametrize(
    ("code", "source"),
    (
        ("ignore-without-code", "value: str = 1  # type: ignore\n"),
        (
            "exhaustive-match",
            (
                "from enum import Enum\n"
                "class Choice(Enum):\n"
                "    FIRST = 1\n"
                "    SECOND = 2\n"
                "def choose(value: Choice) -> None:\n"
                "    match value:\n"
                "        case Choice.FIRST:\n"
                "            pass\n"
            ),
        ),
    ),
)
def test_configured_mypy_reports_error(
    tmp_path: Path, generated_config: Path, code: str, source: str
) -> None:
    script = tmp_path / "example.py"
    script.write_text(source, encoding="utf-8")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "mypy",
            "--config-file",
            str(generated_config),
            str(script),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=60,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    assert f"[{code}]" in result.stdout, result.stdout + result.stderr


def test_suite_disables_network_sockets() -> None:
    with (
        pytest.warns(UserWarning, match="socket"),
        pytest.raises(SocketBlockedError, match="socket"),
    ):
        socket.socket()
