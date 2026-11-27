"""Inspect authored files, Python package layout and repository checker settings."""

from __future__ import annotations

import ast
import os
import subprocess
import tomllib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from python_standards.errors import PythonStandardsError
from python_standards.source_rules import Diagnostic


class CheckerError(PythonStandardsError):
    pass


@dataclass(frozen=True, slots=True)
class Project:
    root: Path
    data: dict[str, object]


def relative_path(root: Path, path: Path) -> Path:
    return path.resolve().relative_to(root.resolve())


_EXCLUDED_DIRECTORIES = {".git", ".venv", "venv", "__pycache__", "node_modules"}


def _git_files(root: Path) -> set[Path] | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"],
            capture_output=True,
            timeout=10,
        )
    except FileNotFoundError:
        return None
    except (OSError, subprocess.TimeoutExpired) as error:
        raise CheckerError(f"git ls-files failed: {error}") from error
    if result.returncode:
        if b"not a git repository" in result.stderr:
            return None
        detail = result.stderr.decode(errors="replace").strip()
        raise CheckerError(f"git ls-files failed: {detail}")
    return {Path(os.fsdecode(name)) for name in result.stdout.split(b"\0") if name}


def _in_nested_git(root: Path, path: Path) -> bool:
    for parent in path.parents:
        if parent == Path():
            break
        if (root / parent / ".git").exists():
            return True
    return False


def authored_files(root: Path) -> set[Path]:
    indexed = _git_files(root)
    if indexed is not None:
        return {
            path
            for path in indexed
            if _EXCLUDED_DIRECTORIES.isdisjoint(path.parts)
            and not _in_nested_git(root, path)
            and not (root / path).is_symlink()
            and (root / path).is_file()
        }
    files: set[Path] = set()
    for directory, folders, names in root.walk():
        relative = directory.relative_to(root)
        folders[:] = [
            name
            for name in folders
            if name not in _EXCLUDED_DIRECTORIES
            and not (directory / name / ".git").exists()
        ]
        for name in names:
            path = directory / name
            if not path.is_symlink() and path.is_file():
                files.add(relative / name)
    return files


def read_projects(root: Path, files: set[Path]) -> list[Project]:
    projects: list[Project] = []
    for path in sorted(files):
        if path.name != "pyproject.toml":
            continue
        try:
            data = tomllib.loads((root / path).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
            raise CheckerError(f"cannot read {path}: {error}") from error
        if not isinstance(data, dict):
            raise CheckerError(f"invalid TOML root in {path}")
        projects.append(Project(path.parent, data))
    return projects


def _project_value(project: Project, *keys: str) -> object | None:
    value: object = project.data
    for key in keys:
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


def _project_name(project: Project) -> str | None:
    value = _project_value(project, "project", "name")
    return value if isinstance(value, str) else None


def _is_script(project: Project) -> bool:
    return _project_value(project, "tool", "uv", "package") is False


def _package_name(name: str) -> str:
    return name.lower().replace("-", "_").replace(".", "_")


def _source_roots(root: Path, projects: Sequence[Project]) -> dict[Path, Path]:
    result: dict[Path, Path] = {}
    for project in projects:
        source = project.root / "src"
        if (root / source).is_dir():
            result[source] = project.root
    return result


def parse_module(root: Path, path: Path) -> ast.Module:
    try:
        return ast.parse((root / path).read_text(encoding="utf-8"), filename=str(path))
    except (OSError, UnicodeDecodeError, SyntaxError) as error:
        raise CheckerError(f"cannot parse {path}: {error}") from error


def _module_name(path: Path, source_roots: dict[Path, Path]) -> str | None:
    for source in source_roots:
        try:
            relative = path.relative_to(source)
        except ValueError:
            continue
        parts = list(relative.with_suffix("").parts)
        if not parts:
            return None
        if parts[-1] == "__init__":
            parts.pop()
        return ".".join(parts)
    return None


def module_names(
    root: Path, projects: Sequence[Project], files: Sequence[Path]
) -> dict[Path, str]:
    roots = _source_roots(root, projects)
    return {path: name for path in files if (name := _module_name(path, roots))}


def entry_functions(projects: Sequence[Project]) -> dict[str, set[str]]:
    entries: dict[str, set[str]] = {}
    for project in projects:
        scripts = _project_value(project, "project", "scripts")
        if isinstance(scripts, dict):
            for value in scripts.values():
                if isinstance(value, str) and ":" in value:
                    module, _, function = value.partition(":")
                    entries.setdefault(module, set()).add(function)
    return entries


def structure_diagnostics(root: Path, projects: Sequence[Project]) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    for project in projects:
        pyproject = project.root / "pyproject.toml"
        name = _project_name(project)
        source = root / project.root / "src"
        if name and not _is_script(project):
            if not source.is_dir():
                diagnostics.append(
                    Diagnostic(
                        pyproject, 1, "PY002", "package project needs src layout"
                    )
                )
            else:
                expected = _package_name(name)
                configured = _project_value(
                    project, "tool", "uv", "build-backend", "module-name"
                )
                module = configured if isinstance(configured, str) else expected
                package = root / project.root / "src" / Path(*module.split("."))
                if not package.is_dir():
                    diagnostics.append(
                        Diagnostic(
                            pyproject,
                            1,
                            "PY004",
                            "distribution name must match import package",
                        )
                    )
                elif (package / "__init__.py").is_file() and not (
                    package / "py.typed"
                ).is_file():
                    diagnostics.append(
                        Diagnostic(
                            relative_path(root, package / "__init__.py"),
                            1,
                            "PY003",
                            "package needs py.typed",
                        )
                    )
        if name and not source.is_dir() and not _is_script(project):
            diagnostics.append(
                Diagnostic(
                    pyproject,
                    1,
                    "PY005",
                    "standalone script project needs tool.uv.package = false",
                )
            )
    root_project = next(
        (project for project in projects if project.root == Path()), None
    )
    if root_project and (_is_script(root_project) or not (root / "src").is_dir()):
        for project in projects:
            name = _project_name(project)
            if project.root == Path() or name is None or _is_script(project):
                continue
            expected_package = Path("packages") / name
            if project.root != expected_package:
                diagnostics.append(
                    Diagnostic(
                        project.root / "pyproject.toml",
                        1,
                        "PY006",
                        "nested library belongs in packages/<distribution-name>",
                    )
                )
    return diagnostics


def test_diagnostics(
    root: Path, projects: Sequence[Project], files: set[Path]
) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    test_inits = {
        path for path in files if path.name == "__init__.py" and "tests" in path.parts
    }
    for path in sorted(test_inits):
        diagnostics.append(Diagnostic(path, 1, "PY014", "tests must not be a package"))
    for project in projects:
        source = project.root / "src"
        tests = project.root / "tests"
        if not (root / tests).is_dir() or not (root / source).is_dir():
            continue
        sources = {
            module.stem
            for module in files
            if module.is_relative_to(source)
            and module.suffix == ".py"
            and module.name not in {"__init__.py", "__main__.py"}
        }
        for test in files:
            if (
                not test.is_relative_to(tests)
                or not test.match("test_*.py")
                or test.name == "test_import.py"
                or test.stem.removeprefix("test_") in sources
            ):
                continue
            diagnostics.append(
                Diagnostic(
                    test,
                    1,
                    "PY014",
                    "test module has no matching source module",
                )
            )
    return diagnostics


def exception_settings(
    projects: Sequence[Project], files: set[Path]
) -> tuple[dict[tuple[Path, str], str], list[Diagnostic]]:
    root_project = next(
        (project for project in projects if project.root == Path()), None
    )
    if not root_project:
        return {}, []
    configured = _project_value(root_project, "tool", "python-standards", "exceptions")
    if configured is None:
        return {}, []
    diagnostics: list[Diagnostic] = []
    exceptions: dict[tuple[Path, str], str] = {}
    if not isinstance(configured, list):
        return {}, [
            Diagnostic(Path("pyproject.toml"), 1, "PY000", "exceptions must be a list")
        ]
    for item in configured:
        if not isinstance(item, dict):
            diagnostics.append(
                Diagnostic(
                    Path("pyproject.toml"),
                    1,
                    "PY000",
                    "exception needs path, rule and reason",
                )
            )
            continue
        path, rule, reason = item.get("path"), item.get("rule"), item.get("reason")
        if (
            not isinstance(path, str)
            or not isinstance(rule, str)
            or not isinstance(reason, str)
            or not reason
            or set(item) != {"path", "rule", "reason"}
            or any(token in path for token in "*?[")
        ):
            diagnostics.append(
                Diagnostic(
                    Path("pyproject.toml"),
                    1,
                    "PY000",
                    "exception needs exact path, rule and reason",
                )
            )
            continue
        relative = Path(path)
        if relative.is_absolute() or relative not in files:
            diagnostics.append(
                Diagnostic(
                    Path("pyproject.toml"),
                    1,
                    "PY000",
                    "exception path is not an authored file",
                )
            )
            continue
        exceptions[(relative, rule)] = reason
    return exceptions, diagnostics
