---
name: naming
description: Use when naming or renaming a Python module, class, function, method, variable or constant.
---

# Python naming

Owns how Python items are named.

## Baseline

- PEP 8 names: `snake_case` functions, variables and modules; `PascalCase` classes with acronyms capitalised
  (`HTTPClient`); `UPPER_CASE` module constants. [modules](../modules-and-exports/SKILL.md) owns public/internal visibility.
  Enforced by ruff `N`. Source: PEP 8. [ecosystem]
- Names do not shadow builtins (`id`, `type`, `list`, `input`). Enforced by ruff `A`. Source: PEP 8. [ecosystem]

## Check

For a new or renamed item, check that its name follows PEP 8 and does not shadow a builtin.
