---
name: code-style
description: Use when writing or reviewing Python syntax, idioms, names, type annotations, formatting or lint suppressions.
---

# Python code style

Owns syntax and idioms, naming, annotation style, formatting and lint policy. [imports](../imports/SKILL.md) owns imports.

## Baseline

### Formatting and lint

- `ruff format` with its defaults (88 columns, double quotes) is the only layout rule; never hand-format.
  Source: ruff formatter docs. [ecosystem]
- The ruff rule set [build and tooling](../toolchain/SKILL.md) configures is the lint policy. A suppression names its rule
  (`# noqa: B008`), never a bare `# noqa`. Enforced by Ruff `PGH004`. Source: ruff docs. [bootstrap default]

### Naming

- PEP 8 names: `snake_case` functions, variables and modules; `PascalCase` classes with acronyms capitalised
  (`HTTPClient`); `UPPER_CASE` module constants. [modules](../modules-and-exports/SKILL.md) owns public/internal visibility.
  Enforced by ruff `N`. Source: PEP 8. [ecosystem]
- Names do not shadow builtins (`id`, `type`, `list`, `input`). Enforced by ruff `A`. Source: PEP 8. [ecosystem]

### Annotations

- Every function signature, including tests, is fully annotated; annotate a local only when inference cannot see
  the type. Enforced by mypy strict. Source: mypy docs. [bootstrap default]
- Current syntax only: built-in generics (`list[str]`), `X | None`, `type Alias = ...`, PEP 695 generics
  (`def first[T](items: Sequence[T]) -> T`) and abstract types from `collections.abc`. Never `typing.List`,
  `Optional`, `Union` or `TypeVar` boilerplate. Enforced by ruff `UP`. Source: PEP 585, 604, 695. [ecosystem]
- Parameters take the most abstract type the function uses (`Iterable`, `Sequence`, `Mapping`); returns are
  concrete. Source: typing.python.org best practices. [ecosystem]
- `Any`, `cast` and `# type: ignore[code]` appear only at an untyped boundary, and an ignore always names its
  error code. Enforced by Ruff `ANN401` and mypy `ignore-without-code`. Source: mypy docs. [bootstrap default]

### Idioms

- f-strings for formatting text; `logging` calls pass arguments (`log.info("loaded %s", path)`) so formatting is
  lazy. Enforced by Ruff `G004`. Source: PEP 498; logging HOWTO. [ecosystem]
- Paths are `pathlib.Path`, never `os.path` string handling. Enforced by ruff `PTH`. Source: pathlib docs.
  [ecosystem]
- Files, locks, connections and anything with a `close` live in a `with` block. Text I/O passes
  `encoding="utf-8"`, since the default depends on the platform. Enforced by Ruff `PLW1514`.
  Source: PEP 343, PEP 597. [ecosystem]
- Compare with `None` by `is` / `is not`. Test a container by truthiness only when `None` and empty mean the same;
  otherwise compare explicitly. Source: PEP 8. [ecosystem]
- No mutable default arguments: default to `None` and build inside, or `field(default_factory=...)` on a
  dataclass. Enforced by ruff `B006`, `RUF009`. Source: Python tutorial, "Default Argument Values". [ecosystem]
- Loop over items, not indices: `enumerate`, `zip(..., strict=True)`, unpacking and `dict.items()`. Source:
  ruff `B905`, `SIM`; *Effective Python*. [ecosystem]
- A comprehension builds a collection from one loop with an optional filter; once it nests twice or has side
  effects it becomes a loop. A single-pass pipeline is a generator. Enforced for depth by `PY001`. Source: *Effective Python*.
  [bootstrap default]
- `match` is for destructuring structured data or dispatching on a closed set; an `if` chain stays an `if` chain.
  Source: PEP 636. [bootstrap default]
- Output for the user is `print` (or the CLI library's equivalent); diagnostics are `logging` through
  `logging.getLogger(__name__)`. Only an entry point configures handlers. Enforced by Ruff `LOG002`, `LOG015`.
  Source: logging HOWTO, "Configuring Logging for a Library". [ecosystem]
- A docstring documents public API whose name and signature do not already say it; no docstring restates a name.
  Source: PEP 257. [bootstrap default]

```python
def format_label(name: str, count: int) -> str:
    return f"{name}: {count}"
```

## Check

For implementation and review, check types, failures and the tests that establish the intended behavior. [Error handling](../error-handling/SKILL.md) · [Testing](../testing/SKILL.md)
