---
name: domain-design
description: Use when modelling Python records, values, invariants or shared behavior, or deciding which type owns a rule.
---

# Python domain design

Owns how records, values, invariants and shared behaviour are modelled; closed choices belong to [enums](../enums/SKILL.md).
Entities, aggregates, layers and persistence mapping are house
decisions; none is recorded.

## Baseline

- Data with named fields that crosses a function boundary is a class, normally a `@dataclass`; never a `dict`
  with string keys or a positional tuple. A `dict` is for genuinely keyed data. Source: dataclasses docs;
  *Fluent Python* ch. 5. [bootstrap default]
- A value is `@dataclass(frozen=True, slots=True)`. A record is mutable only when it has identity and changes over
  time. Why: immutable values can be shared, hashed and reasoned about. Source: dataclasses docs.
  [bootstrap default]
- An invariant is checked once, where the value is built (`__post_init__` or a named `classmethod` constructor),
  and the type then carries it; callers do not re-validate. Source: Alexis King, "Parse, don't validate".
  [bootstrap default]
- Behaviour shared by unrelated types is a `typing.Protocol`. Inheritance is for a genuine is-a relationship that
  shares implementation; an `abc.ABC` only where runtime enforcement is needed. Source: PEP 544; *Fluent Python*
  ch. 13. [bootstrap default]

## House

- Put behaviour that depends on an owned type's data or invariants on that type. Use a module-level function
  for a stateless operation on standard-library or third-party objects, or one with no natural type owner.
  A function taking an object is the usual alternative to a C# extension method; it is called as
  `operation(value)`. Do not introduce a class containing only static methods to provide a namespace;
  [modules](../modules-and-exports/SKILL.md) owns meaningful module names. Enforced by `PY015`. [house]
- Keep provider lookups and serialization with the adapter that owns the connection. Pass domain values
  directly to the operation that uses them. For example, a workflow gives its model-family enum to the
  session launcher. The adapter resolves the provider's current model ID when it builds the request.
  If retry needs the exact value, record it from the launch result. During review, trace provider facts
  to their owning adapter and move duplicate interpretation out of workflows and command handlers. [house]
- Use `staticmethod` when an operation belongs to an existing class but needs neither its instance nor the
  class itself; use `classmethod` when it needs the class, such as a named constructor. Add a wrapper or
  subclass only for a concrete modelling or behavioural need, not merely to obtain method-call syntax.
  Enforced by Ruff `PLR6301`.
  These choices do not require DDD layers or a domain type around every external object. [house]
- Construction can establish an immutable value's invariants; it cannot guarantee that external state stays
  valid. Recheck changeable filesystem, process or network facts when the operation needs them. [house]

Why: keep behaviour with its real owner while using Python's existing functions and modules for independent
operations. Source: Tommy, 2026-10-26, following the path-comparison repair;
[Python tutorial: classes and namespaces](https://docs.python.org/3/tutorial/classes.html),
[static and class methods](https://docs.python.org/3/library/functions.html#staticmethod), and
[path operations and filesystem queries](https://docs.python.org/3/library/pathlib.html).

```python
from dataclasses import dataclass
from pathlib import Path


def has_suffix(path: Path, suffix: str) -> bool:
    return path.suffix.casefold() == suffix.casefold()


@dataclass(frozen=True, slots=True)
class PageCount:
    pages: int

    def __post_init__(self) -> None:
        if self.pages < 1:
            raise ValueError("Page count must be positive")

    def combined(self, other: "PageCount") -> "PageCount":
        return PageCount(self.pages + other.pages)


is_pdf = has_suffix(Path("report.PDF"), ".pdf")
total = PageCount(3).combined(PageCount(2))
```

## Check

For modeling or dispatch, identify where the invariant belongs and how callers select behavior. [Enums](../enums/SKILL.md) · [Dispatch](../dispatch/SKILL.md)
