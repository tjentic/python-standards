---
name: code-style
description: "Use when writing, editing or reviewing any Python code: syntax, idioms, type annotations, formatting, or noqa and type: ignore suppressions."
---

# Python code style

Owns syntax and idioms, annotation style, formatting and lint policy.

[imports](../imports/SKILL.md) owns imports.

## Formatting and lint

- Leave all layout to `ruff format` with its defaults (88 columns, double quotes).
- Follow the ruff rule set [toolchain](../toolchain/SKILL.md) configures; name the rule in a suppression (`# noqa: B008`).

## Annotations

- Fully annotate every function signature, tests included; annotate a local only when inference cannot see its type.
- Use built-in generics (`list[str]`), `X | None`, `type Alias = ...`, PEP 695 generics (`def first[T](items: Sequence[T]) -> T`) and `collections.abc` abstract types.
- Type parameters as the most abstract type the function uses (`Iterable`, `Sequence`, `Mapping`), and returns as concrete types.
- Use `Any`, `cast` and `# type: ignore[code]` only at an untyped boundary; name the error code in an ignore.

## Idioms

- Format text with f-strings; pass `logging` call arguments (`log.info("loaded %s", path)`).
- Use `pathlib.Path` for paths.
- Hold files, locks, connections and anything with a `close` in a `with` block. Pass `encoding="utf-8"` to text I/O.
- Compare with `None` by `is` or `is not`. Test a container by truthiness only when `None` and empty mean the same.
- Default a mutable parameter to `None` and build it inside the function, or use `field(default_factory=...)` on a dataclass.
- Loop with `enumerate`, `zip(..., strict=True)`, unpacking and `dict.items()`.
- Build a collection from one loop with an optional filter as a comprehension; use a loop once it nests twice or has side effects, and a generator for a single-pass pipeline.
- Use `match` to destructure structured data or dispatch on a closed set; otherwise keep an `if` chain.
- Print user output with `print` or the CLI library's equivalent, and diagnostics with `logging.getLogger(__name__)`; configure handlers only in an entry point.
- Write a docstring for public API whose name and signature don't already say it.

## Check

Check that layout is `ruff format`'s, every signature is annotated and each suppression names its rule.
