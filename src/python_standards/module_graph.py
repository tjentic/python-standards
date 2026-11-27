"""Rules that follow imports, enum members or exception roots across modules."""

from __future__ import annotations

import ast
from collections.abc import Sequence
from pathlib import Path

from python_standards.source_rules import (
    Diagnostic,
    diagnostic,
    imported_names,
    qualified_name,
)


def _relative_import(module: str, path: Path, node: ast.ImportFrom) -> str | None:
    package = module if path.name == "__init__.py" else module.rpartition(".")[0]
    if not node.level:
        return node.module
    if not package:
        return None
    parts = package.split(".")
    base = parts[: len(parts) - node.level + 1]
    if node.module:
        base.extend(node.module.split("."))
    return ".".join(base)


def _runtime_imports(
    tree: ast.Module, module: str, path: Path, known: set[str]
) -> set[str]:
    result: set[str] = set()

    def visit(nodes: Sequence[ast.stmt], guarded: bool = False) -> None:
        for node in nodes:
            if isinstance(node, ast.If):
                check = qualified_name(node.test, {})
                is_type = (
                    isinstance(node.test, ast.Name) and node.test.id == "TYPE_CHECKING"
                ) or check == "typing.TYPE_CHECKING"
                visit(node.body, guarded or is_type)
                visit(node.orelse, guarded)
            elif not guarded and isinstance(node, ast.Import):
                for item in node.names:
                    if item.name in known:
                        result.add(item.name)
            elif not guarded and isinstance(node, ast.ImportFrom):
                base = _relative_import(module, path, node)
                if not base:
                    continue
                for item in node.names:
                    candidate = f"{base}.{item.name}"
                    if candidate in known:
                        result.add(candidate)
                if base in known:
                    result.add(base)

    visit(tree.body)
    return result


def _cycles(
    trees: dict[Path, ast.Module], modules: dict[Path, str]
) -> list[Diagnostic]:
    paths = {module: path for path, module in modules.items()}
    known = set(paths)
    graph = {
        module: _runtime_imports(trees[path], module, path, known)
        for module, path in paths.items()
    }
    stack: list[str] = []
    visiting: set[str] = set()
    complete: set[str] = set()
    found: set[frozenset[str]] = set()

    def visit(module: str) -> None:
        if module in complete:
            return
        if module in visiting:
            found.add(frozenset(stack[stack.index(module) :]))
            return
        visiting.add(module)
        stack.append(module)
        for target in graph[module]:
            visit(target)
        stack.pop()
        visiting.remove(module)
        complete.add(module)

    for module in graph:
        visit(module)
    diagnostics: list[Diagnostic] = []
    for cycle in found:
        for module in cycle:
            diagnostics.append(
                Diagnostic(
                    paths[module],
                    1,
                    "PY010",
                    "move the shared contract into its owner",
                )
            )
    return diagnostics


def _enum_classes(
    trees: dict[Path, ast.Module], modules: dict[Path, str]
) -> tuple[set[str], set[tuple[Path, str]]]:
    classes: set[str] = set()
    local: set[tuple[Path, str]] = set()
    for path, tree in trees.items():
        imports = imported_names(tree)
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and any(
                (qualified_name(base, imports) or "").rsplit(".", 1)[-1]
                in {"Enum", "StrEnum", "IntEnum"}
                for base in node.bases
            ):
                local.add((path, node.name))
                if module := modules.get(path):
                    classes.add(f"{module}.{node.name}")
    return classes, local


def _enum_dicts(
    trees: dict[Path, ast.Module], modules: dict[Path, str]
) -> list[Diagnostic]:
    enums, local = _enum_classes(trees, modules)
    diagnostics: list[Diagnostic] = []
    for path, tree in trees.items():
        imports = imported_names(tree)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Dict):
                continue
            for key in node.keys:
                name = (
                    qualified_name(key.value, imports)
                    if isinstance(key, ast.Attribute)
                    else None
                )
                is_local = (
                    isinstance(key, ast.Attribute)
                    and isinstance(key.value, ast.Name)
                    and (path, key.value.id) in local
                )
                if name in enums or is_local:
                    diagnostics.append(
                        diagnostic(
                            path, node, "PY013", "put enum data on the enum member"
                        )
                    )
                    break
    return diagnostics


def _exceptions(
    trees: dict[Path, ast.Module], modules: dict[Path, str]
) -> list[Diagnostic]:
    definitions: dict[str, tuple[Path, ast.ClassDef, list[str]]] = {}
    for path, tree in trees.items():
        imports = imported_names(tree)
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                definitions[f"{modules[path]}.{node.name}"] = (
                    path,
                    node,
                    [qualified_name(base, imports) or "" for base in node.bases],
                )
    for name, (path, node, bases) in tuple(definitions.items()):
        module = modules[path]
        resolved = [
            f"{module}.{base}" if f"{module}.{base}" in definitions else base
            for base in bases
        ]
        definitions[name] = (path, node, resolved)
    custom: set[str] = set()
    changed = True
    while changed:
        changed = False
        for name, (_, _, bases) in definitions.items():
            if name not in custom and any(
                base.rsplit(".", 1)[-1]
                in {
                    "Exception",
                    "RuntimeError",
                    "ValueError",
                    "TypeError",
                    "LookupError",
                    "OSError",
                }
                or base in custom
                for base in bases
            ):
                custom.add(name)
                changed = True
    diagnostics: list[Diagnostic] = []
    for package in {module.split(".")[0] for module in modules.values() if module}:
        expected = f"{package.title().replace('_', '')}Error"
        members = {name for name in custom if name.split(".")[0] == package}
        roots: set[str] = set()
        for name in members:
            is_child = False
            for base in definitions[name][2]:
                if base in members:
                    is_child = True
                    break
            if not is_child:
                roots.add(name)
        desired = {name for name in roots if name.rsplit(".", 1)[-1] == expected}
        if members and (len(roots) != 1 or len(desired) != 1):
            for name in roots:
                path, node, _ = definitions[name]
                diagnostics.append(
                    diagnostic(
                        path,
                        node,
                        "PY011",
                        f"custom exceptions need one {expected} root",
                    )
                )
    return diagnostics


def graph_diagnostics(
    trees: dict[Path, ast.Module], modules: dict[Path, str]
) -> list[Diagnostic]:
    source_trees = {path: trees[path] for path in modules}
    diagnostics = _cycles(source_trees, modules)
    diagnostics.extend(_enum_dicts(trees, modules))
    diagnostics.extend(_exceptions(source_trees, modules))
    return diagnostics
