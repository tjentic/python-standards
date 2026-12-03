---
name: domain-design
description: Use when modelling Python records, values, invariants or shared behavior, or deciding which type owns a rule.
---

# Python domain design

Owns how records, values, invariants and shared behaviour are modelled.

[enums](../enums/SKILL.md) owns closed choices. No convention is recorded for entities, aggregates, layers or persistence mapping.

- Data with named fields that crosses a function boundary is a class, normally a `@dataclass`. A `dict` is for genuinely keyed data.
- A value is `@dataclass(frozen=True, slots=True)`. A record is mutable only when it has identity and changes over time.
- An invariant is checked once, where the value is built (`__post_init__` or a named `classmethod` constructor); the type then carries it and callers rely on it. Construction cannot guarantee that external state stays valid, so recheck changeable filesystem, process or network facts when the operation needs them.
- Behaviour shared by unrelated types is a `typing.Protocol`. Inheritance is for a genuine is-a relationship that shares implementation; `abc.ABC` only where runtime enforcement is needed.
- Behaviour that depends on an owned type's data or invariants lives on that type. A module-level function, called as `operation(value)`, serves a stateless operation on standard-library or third-party objects or one with no natural type owner; [modules](../modules-and-exports/SKILL.md) owns meaningful module names.
- `staticmethod` suits an operation that belongs to an existing class but needs neither instance nor class; `classmethod` suits one that needs the class, such as a named constructor. A namespace is a module, not a class of only static methods. A wrapper or subclass needs a concrete modelling or behavioural need. No DDD layers or domain type around every external object are required.
- Provider lookups and serialization live with the adapter that owns the connection; domain values pass directly to the operation that uses them. For example, a workflow gives its model-family enum to the session launcher, and the adapter resolves the provider's current model ID when it builds the request. If retry needs the exact value, record it from the launch result. In review, trace provider facts to their owning adapter and move duplicate interpretation out of workflows and command handlers.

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

Check where the invariant belongs and how callers select behavior. [Enums](../enums/SKILL.md) · [Dispatch](../dispatch/SKILL.md)
