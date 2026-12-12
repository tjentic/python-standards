---
name: domain-design
description: Use when writing, changing or reviewing any Python class, dataclass, function or method, including small helpers, or deciding how to model a record, value, invariant or shared behaviour, or which type owns a rule.
---

# Python domain design

Owns how records, values, invariants and shared behaviour are modelled.

[enums](../enums/SKILL.md) owns closed choices. Entities, aggregates, layers and persistence mapping have no recorded convention.

- Make data with named fields that crosses a function boundary a class, normally a `@dataclass`; use a `dict` for genuinely keyed data.
- Make a value `@dataclass(frozen=True, slots=True)`, and a record mutable only when it has identity and changes over time.
- Check an invariant once, where the value is built (`__post_init__` or a named `classmethod` constructor), and rely on the type after that. Recheck changeable filesystem, process or network facts when the operation needs them.
- Type behaviour shared by unrelated types as a `typing.Protocol`. Use inheritance for a genuine is-a relationship that shares implementation, and `abc.ABC` only where runtime enforcement is needed.
- Put behaviour that depends on an owned type's data or invariants on that type. Use a module-level function, `operation(value)`, for a stateless operation on standard-library or third-party objects or one with no natural owner; [modules and exports](../modules-and-exports/SKILL.md) owns module names.
- Use `staticmethod` for an operation that belongs to an existing class but needs neither instance nor class, and `classmethod` for one that needs the class, such as a named constructor. Use a module, not a class of static methods, as a namespace. Add a wrapper, subclass or layer only for a concrete modelling or behavioural need.
- Keep provider lookups and serialisation in the adapter that owns the connection, and pass domain values to it directly: a workflow gives its model-family enum to the session launcher, whose adapter resolves the provider's model ID when building the request. When retry needs the exact value, record it from the launch result. In review, move duplicate interpretation of provider facts from workflows and command handlers to the owning adapter.

```python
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
```

## Check

Check where the invariant belongs and how callers select behavior. [Enums](../enums/SKILL.md) · [Dispatch](../dispatch/SKILL.md)
