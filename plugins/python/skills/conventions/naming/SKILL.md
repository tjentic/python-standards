---
name: naming
description: Use when naming, renaming or reviewing the name of any Python module, class, function, method, variable or constant, including while writing new code.
---

# Python naming

Owns how Python items are named.

- Use PEP 8 names: `snake_case` functions, variables and modules; `PascalCase` classes with acronyms capitalised (`HTTPClient`); `UPPER_CASE` module constants. [modules and exports](../modules-and-exports/SKILL.md) owns public and internal visibility.
- Choose names that shadow no builtin (`id`, `type`, `list`, `input`).

## Check

Check that each new or renamed item follows PEP 8 and shadows no builtin.
