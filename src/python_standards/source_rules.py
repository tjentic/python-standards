"""Mechanical rules that can be evaluated from one Python module."""

from __future__ import annotations

import ast
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Diagnostic:
    path: Path
    line: int
    rule: str
    message: str


def diagnostic(path: Path, node: ast.AST, rule: str, message: str) -> Diagnostic:
    return Diagnostic(path, getattr(node, "lineno", 1), rule, message)


def _is_test(path: Path) -> bool:
    return (
        "tests" in path.parts
        or path.name.startswith("test_")
        or path.name == "conftest.py"
    )


def imported_names(tree: ast.Module) -> dict[str, str]:
    names: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for item in node.names:
                names[item.asname or item.name.split(".")[0]] = (
                    item.name if item.asname else item.name.split(".")[0]
                )
        elif isinstance(node, ast.ImportFrom) and node.module:
            for item in node.names:
                names[item.asname or item.name] = f"{node.module}.{item.name}"
    return names


def qualified_name(node: ast.AST, imports: dict[str, str]) -> str | None:
    if isinstance(node, ast.Name):
        return imports.get(node.id, node.id)
    if isinstance(node, ast.Attribute):
        base = qualified_name(node.value, imports)
        return f"{base}.{node.attr}" if base else None
    return None


def _comprehensions(tree: ast.Module, path: Path) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    types = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
    for node in ast.walk(tree):
        if not isinstance(node, types):
            continue
        nested = any(
            child is not node and isinstance(child, types) for child in ast.walk(node)
        )
        if len(node.generators) > 1 or nested:
            diagnostics.append(
                diagnostic(path, node, "PY001", "use one comprehension generator")
            )
    return diagnostics


def _modules(tree: ast.Module, path: Path) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    if not _is_test(path) and any(
        part in {"utils", "helpers", "common", "misc"}
        for part in path.with_suffix("").parts
    ):
        diagnostics.append(
            Diagnostic(path, 1, "PY007", "rename the module for its responsibility")
        )
    if path.name == "__init__.py":
        for index, node in enumerate(tree.body):
            if (
                index == 0
                and isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                continue
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                continue
            if _is_all_assignment(node):
                continue
            diagnostics.append(
                diagnostic(path, node, "PY008", "__init__.py only exports public names")
            )
    for walked in ast.walk(tree):
        if (
            isinstance(walked, (ast.FunctionDef, ast.AsyncFunctionDef))
            and walked.name == "__del__"
        ):
            diagnostics.append(
                diagnostic(
                    path, walked, "PY012", "use explicit cleanup instead of __del__"
                )
            )
        if isinstance(walked, ast.ClassDef):
            members = [
                member
                for member in walked.body
                if not (
                    isinstance(member, ast.Expr)
                    and isinstance(member.value, ast.Constant)
                    and isinstance(member.value.value, str)
                )
            ]
            all_static = bool(members)
            for member in members:
                if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    is_static = any(
                        qualified_name(item, {})
                        in {"staticmethod", "builtins.staticmethod"}
                        for item in member.decorator_list
                    )
                else:
                    is_static = False
                if not is_static:
                    all_static = False
                    break
            if all_static:
                diagnostics.append(
                    diagnostic(
                        path,
                        walked,
                        "PY015",
                        "use module functions instead of staticmethod-only class",
                    )
                )
    return diagnostics


def _is_all_assignment(node: ast.stmt) -> bool:
    target: ast.expr | None
    value: ast.expr | None
    if isinstance(node, ast.Assign):
        target = node.targets[0] if len(node.targets) == 1 else None
        value = node.value
    elif isinstance(node, ast.AnnAssign):
        target = node.target
        value = node.value
    else:
        return False
    return isinstance(target, ast.Name) and target.id == "__all__" and _all_value(value)


def _all_value(node: ast.expr | None) -> bool:
    if isinstance(node, (ast.List, ast.Tuple)):
        return all(
            isinstance(item, ast.Constant) and isinstance(item.value, str)
            for item in node.elts
        )
    return (
        isinstance(node, ast.BinOp)
        and isinstance(node.op, ast.Add)
        and _all_value(node.left)
        and _all_value(node.right)
    )


def _is_main_guard(node: ast.If) -> bool:
    return (
        isinstance(node.test, ast.Compare)
        and isinstance(node.test.left, ast.Name)
        and node.test.left.id == "__name__"
        and len(node.test.ops) == 1
        and isinstance(node.test.ops[0], ast.Eq)
        and len(node.test.comparators) == 1
        and isinstance(node.test.comparators[0], ast.Constant)
        and node.test.comparators[0].value == "__main__"
    )


def _executed_nodes(tree: ast.Module) -> Iterable[ast.AST]:
    def visit(node: ast.AST) -> Iterable[ast.AST]:
        yield node
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for decorator in node.decorator_list:
                yield from visit(decorator)
            for default in [*node.args.defaults, *node.args.kw_defaults]:
                if default:
                    yield from visit(default)
            return
        if isinstance(node, ast.Lambda):
            for default in [*node.args.defaults, *node.args.kw_defaults]:
                if default:
                    yield from visit(default)
            return
        if isinstance(node, ast.If) and _is_main_guard(node):
            yield from visit(node.test)
            for statement in node.orelse:
                yield from visit(statement)
            return
        for child in ast.iter_child_nodes(node):
            yield from visit(child)

    for statement in tree.body:
        yield from visit(statement)


def _io(tree: ast.Module, path: Path, imports: dict[str, str]) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    calls = {
        "open",
        "builtins.open",
        "io.open",
        "subprocess.run",
        "subprocess.check_call",
        "subprocess.check_output",
        "subprocess.Popen",
        "socket.create_connection",
        "urllib.request.urlopen",
        "requests.get",
        "requests.post",
        "requests.request",
        "logging.basicConfig",
        "logging.config.fileConfig",
        "logging.config.dictConfig",
    }
    path_calls = {
        "open",
        "read_text",
        "read_bytes",
        "write_text",
        "write_bytes",
        "unlink",
        "mkdir",
        "iterdir",
        "glob",
        "rglob",
    }
    path_values: set[str] = set()
    at_import = list(_executed_nodes(tree))
    for node in at_import:
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and isinstance(node.value, ast.Call)
            and qualified_name(node.value.func, imports) in {"pathlib.Path", "Path"}
        ):
            path_values.add(node.targets[0].id)
    for call in at_import:
        if not isinstance(call, ast.Call):
            continue
        name = qualified_name(call.func, imports)
        is_path_call = (
            isinstance(call.func, ast.Attribute)
            and isinstance(call.func.value, ast.Call)
            and qualified_name(call.func.value.func, imports)
            in {"pathlib.Path", "Path"}
            and call.func.attr in path_calls
        )
        is_bound_path_call = (
            isinstance(call.func, ast.Attribute)
            and isinstance(call.func.value, ast.Name)
            and call.func.value.id in path_values
            and call.func.attr in path_calls
        )
        if name in calls or is_path_call or is_bound_path_call:
            diagnostics.append(
                diagnostic(
                    path,
                    call,
                    "PY009",
                    "move I/O into main() or an explicit function",
                )
            )
    for node in at_import:
        if (
            isinstance(node, ast.Subscript)
            and qualified_name(node.value, imports) == "os.environ"
        ):
            diagnostics.append(
                diagnostic(
                    path,
                    node,
                    "PY009",
                    "move environment reads into main() or an explicit function",
                )
            )
    return diagnostics


def _has_main_guard(tree: ast.Module) -> bool:
    return any(isinstance(node, ast.If) and _is_main_guard(node) for node in tree.body)


def _process_state(
    path: Path, tree: ast.Module, entries: set[str], names: dict[str, str]
) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []

    def visit(node: ast.AST, in_entry: bool, scope_depth: int) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # Decorators, annotations and defaults are evaluated outside the body.
            for decorator in node.decorator_list:
                visit(decorator, in_entry, scope_depth)
            visit(node.args, in_entry, scope_depth)
            if node.returns:
                visit(node.returns, in_entry, scope_depth)
            entry_body = scope_depth == 0 and node.name in entries
            for statement in node.body:
                visit(statement, entry_body, scope_depth + 1)
            return
        if isinstance(node, ast.ClassDef):
            scope_depth += 1
        if isinstance(node, (ast.Name, ast.Attribute)):
            name = qualified_name(node, names)
            if not in_entry and name in {"os.environ", "os.getenv", "sys.argv"}:
                diagnostics.append(
                    diagnostic(
                        path,
                        node,
                        "PY016",
                        "process state belongs in an entry-point main()",
                    )
                )
        for child in ast.iter_child_nodes(node):
            visit(child, in_entry, scope_depth)

    visit(tree, False, 0)
    return diagnostics


def file_diagnostics(
    path: Path, tree: ast.Module, entry_names: set[str]
) -> list[Diagnostic]:
    entries = set(entry_names)
    if path.name == "__main__.py" or _has_main_guard(tree):
        entries.add("main")
    names = imported_names(tree)
    diagnostics = _comprehensions(tree, path)
    diagnostics.extend(_modules(tree, path))
    diagnostics.extend(_io(tree, path, names))
    diagnostics.extend(_process_state(path, tree, entries, names))
    if _is_test(path):
        clocks = {
            "datetime.datetime.now",
            "datetime.datetime.utcnow",
            "datetime.now",
            "datetime.utcnow",
            "time.time",
            "time.monotonic",
            "time.perf_counter",
        }
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and qualified_name(node.func, names) in clocks
            ):
                diagnostics.append(
                    diagnostic(path, node, "PY017", "tests need controlled time")
                )
    return diagnostics
