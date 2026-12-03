---
name: code-style
description: Use when writing or reviewing Python syntax, idioms, type annotations, formatting or lint suppressions.
---

# Python code style

Owns syntax and idioms, annotation style, formatting and lint policy.

[imports](../imports/SKILL.md) owns imports.

## Formatting and lint

- `ruff format` with its defaults (88 columns, double quotes) is the only layout rule.
- The ruff rule set [build and tooling](../toolchain/SKILL.md) configures is the lint policy. A suppression names its rule (`# noqa: B008`).

## Annotations

- Every function signature, including tests, is fully annotated; annotate a local only when inference cannot see the type.
- Use built-in generics (`list[str]`), `X | None`, `type Alias = ...`, PEP 695 generics (`def first[T](items: Sequence[T]) -> T`) and abstract types from `collections.abc`.
- Parameters take the most abstract type the function uses (`Iterable`, `Sequence`, `Mapping`); returns are concrete.
- `Any`, `cast` and `# type: ignore[code]` appear only at an untyped boundary, and an ignore names its error code.

## Idioms

- Format text with f-strings; `logging` calls pass arguments (`log.info("loaded %s", path)`).
- Paths are `pathlib.Path`.
- Files, locks, connections and anything with a `close` live in a `with` block. Text I/O passes `encoding="utf-8"`.
- Compare with `None` by `is` / `is not`. Test a container by truthiness only when `None` and empty mean the same.
- Mutable defaults are `None` built inside the function, or `field(default_factory=...)` on a dataclass.
- Loop over items with `enumerate`, `zip(..., strict=True)`, unpacking and `dict.items()`.
- A comprehension builds a collection from one loop with an optional filter; once it nests twice or has side effects it becomes a loop. A single-pass pipeline is a generator.
- `match` destructures structured data or dispatches on a closed set; an `if` chain stays an `if` chain.
- Output for the user is `print` (or the CLI library's equivalent); diagnostics use `logging.getLogger(__name__)`. Only an entry point configures handlers.
- A docstring documents public API whose name and signature do not already say it.

```python
def format_label(name: str, count: int) -> str:
    return f"{name}: {count}"
```

## Check

Check types, failures and the tests that establish the intended behavior. [Error handling](../error-handling/SKILL.md) · [Testing](../testing/SKILL.md)
