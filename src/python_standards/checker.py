"""Check a Python project against the selected mechanical house standards."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from python_standards import module_graph, project_layout, source_rules
from python_standards.project_layout import CheckerError
from python_standards.source_rules import Diagnostic

__all__ = ["CheckerError", "Diagnostic", "check", "main"]


def check(root: Path, paths: Sequence[Path] | None = None) -> list[Diagnostic]:
    root = root.resolve()
    if not root.is_dir():
        raise CheckerError(f"root is not a directory: {root}")
    files = project_layout.authored_files(root)
    projects = project_layout.read_projects(root, files)
    source_paths = sorted(path for path in files if path.suffix == ".py")
    modules = project_layout.module_names(root, projects, source_paths)
    entries = project_layout.entry_functions(projects)
    trees = {path: project_layout.parse_module(root, path) for path in source_paths}

    diagnostics = project_layout.structure_diagnostics(root, projects)
    diagnostics.extend(project_layout.test_diagnostics(root, projects, files))
    for path, tree in trees.items():
        entry_names = entries.get(modules.get(path, ""), set())
        diagnostics.extend(source_rules.file_diagnostics(path, tree, entry_names))
    diagnostics.extend(module_graph.graph_diagnostics(trees, modules))

    exceptions, config_diagnostics = project_layout.exception_settings(projects, files)
    observed = {(item.path, item.rule) for item in diagnostics}
    diagnostics = [
        item for item in diagnostics if (item.path, item.rule) not in exceptions
    ]
    if paths is None:
        for key in exceptions:
            if key not in observed:
                config_diagnostics.append(
                    Diagnostic(Path("pyproject.toml"), 1, "PY000", "stale exception")
                )
    else:
        selected: set[Path] = set()
        for path in paths:
            try:
                selected.add(project_layout.relative_path(root, root / path))
            except ValueError as error:
                raise CheckerError(f"path is outside root: {path}") from error
        diagnostics = [item for item in diagnostics if item.path in selected]
    diagnostics.extend(config_diagnostics)
    return sorted(
        set(diagnostics),
        key=lambda item: (item.path.as_posix(), item.line, item.rule, item.message),
    )


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="project directory")
    parser.add_argument(
        "paths", nargs="*", type=Path, help="limit findings to these files"
    )
    parsed = parser.parse_args(arguments)
    try:
        diagnostics = check(parsed.root, parsed.paths or None)
    except CheckerError as error:
        print(error, file=sys.stderr)
        return 2
    for diagnostic in diagnostics:
        location = f"{diagnostic.path}:{diagnostic.line}:"
        print(f"{location} {diagnostic.rule} {diagnostic.message}")
    return 1 if diagnostics else 0


if __name__ == "__main__":
    raise SystemExit(main())
