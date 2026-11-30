"""Create a new installable Python project from the packaged templates."""

from __future__ import annotations

import argparse
import keyword
import os
import re
import sys
from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryDirectory

from repo_standards import starter_files
from repo_standards.errors import RepoStandardsError

from python_standards.errors import PythonStandardsError


class ScaffoldError(PythonStandardsError):
    """The requested project cannot be created."""


_NAME = re.compile(r"[a-z][a-z0-9]*(?:[-_][a-z0-9]+)*")
_MINOR_VERSION = re.compile(r"3\.([1-9][0-9]*)")
_TOKEN = re.compile(r"__([A-Z_]+)__")
_RESERVED_NAMES = {"src", "tests", "test", "conftest"}
_TEMPLATES = {
    "pyproject.toml": "pyproject.toml.in",
    ".python-version": "python-version.in",
    ".gitattributes": "gitattributes.in",
    ".gitignore": "gitignore.in",
    ".github/workflows/ci.yml": "ci.yml.in",
    "AGENTS.md": "AGENTS.md.in",
    "tests/test_import.py": "test_import.py.in",
}


def _project_files(name: str, python: str, description: str | None) -> dict[Path, str]:
    package = name.replace("-", "_")
    if (
        not _NAME.fullmatch(name)
        or package in _RESERVED_NAMES
        or keyword.iskeyword(package)
        or package in sys.stdlib_module_names
    ):
        raise ScaffoldError(f"invalid project name: {name}")
    minor = _MINOR_VERSION.fullmatch(python)
    if minor is None or int(minor[1]) < 12:
        raise ScaffoldError(f"python must be a minor version 3.12 or newer: {python}")
    if description is not None and (
        not description.strip()
        or not description.isprintable()
        or '"' in description
        or "\\" in description
    ):
        raise ScaffoldError(
            "description must be one non-empty line without quotes or backslashes"
        )

    values = {
        "NAME": name,
        "PACKAGE": package,
        "PYTHON": python,
        "DESCRIPTION": description or "",
    }
    templates = files("python_standards").joinpath("templates")
    rendered: dict[Path, str] = {}
    for output, source in _TEMPLATES.items():
        text = templates.joinpath(source).read_text(encoding="utf-8")
        if description is None:
            text = "".join(
                line
                for line in text.splitlines(keepends=True)
                if "__DESCRIPTION__" not in line
            )
        try:
            rendered[Path(output)] = _TOKEN.sub(lambda match: values[match[1]], text)
        except KeyError as error:
            raise ScaffoldError(
                f"unknown field {error} in template {source}"
            ) from error
    # A regular file imports AGENTS.md. A symlink becomes a plain file in a Windows
    # checkout without symlink support, and Claude then reads no instructions.
    rendered[Path("CLAUDE.md")] = "@AGENTS.md\n"
    rendered[Path("src", package, "__init__.py")] = ""
    rendered[Path("src", package, "py.typed")] = ""
    return rendered


def _publish(staged: Path, project: Path) -> None:
    # Windows rename refuses an existing target. POSIX can replace an empty
    # directory, so claim the name with mkdir before swapping in the staged tree.
    if os.name == "nt":
        staged.rename(project)
        return
    project.mkdir()
    try:
        staged.rename(project)
    except OSError:
        project.rmdir()
        raise


def create(
    destination: Path,
    name: str,
    python: str,
    description: str | None,
    dry_run: bool,
    *,
    selected: tuple[str, ...] = (),
) -> Path:
    rendered = _project_files(name, python, description)
    additions = starter_files((path.as_posix() for path in rendered), selected=selected)
    rendered.update({Path(path): text for path, text in additions.items()})
    if not destination.is_dir():
        raise ScaffoldError(f"destination does not exist: {destination}")
    project = destination / name
    if project.exists() or project.is_symlink():
        raise ScaffoldError(f"project already exists: {project}")
    if dry_run:
        for path in rendered:
            print(project / path)
        return project

    with TemporaryDirectory(
        dir=destination, prefix=".new-python-project-"
    ) as temporary:
        staged = Path(temporary) / name
        staged.mkdir()
        for relative, text in rendered.items():
            output = staged / relative
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(text, encoding="utf-8", newline="\n")
        try:
            _publish(staged, project)
        except FileExistsError as error:
            raise ScaffoldError(f"project already exists: {project}") from error
    print(f"created {project}")
    return project


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="lowercase distribution name")
    parser.add_argument(
        "--destination", required=True, type=Path, help="existing parent directory"
    )
    parser.add_argument(
        "--python",
        default=f"{sys.version_info.major}.{sys.version_info.minor}",
        help="Python minor version (defaults to the running interpreter)",
    )
    parser.add_argument("--description", help="one-line project description")
    parser.add_argument("--dry-run", action="store_true", help="preview project files")
    parser.add_argument(
        "--select",
        action="append",
        default=[],
        metavar="PLUGIN",
        help="also enable this tjentic plugin by name, such as learning",
    )
    args = parser.parse_args(argv)
    try:
        create(
            args.destination,
            args.name,
            args.python,
            args.description,
            args.dry_run,
            selected=tuple(args.select),
        )
    except (ScaffoldError, RepoStandardsError, ValueError, TypeError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
