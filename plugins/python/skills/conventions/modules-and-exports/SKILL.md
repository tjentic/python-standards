---
name: modules-and-exports
description: Use when deciding how Python code divides into modules and packages, creating, splitting, moving, renaming or reviewing one, editing its module-level code or __init__.py, or choosing what it exposes.
---

# Python modules and exports

Owns how our code is divided into named modules and packages and what each exposes.

[project layout](../project-layout/SKILL.md) owns distribution roots and source and test folders; [toolchain](../toolchain/SKILL.md) owns building and delivering packages.

- A module is a file, a package groups modules under a qualified name, and a distribution is the installable artifact holding a package hierarchy. Add a module without a new distribution.
- Name a module for its responsibility (`retry`, `paths`), not a bucket such as `utils`, `helpers`, `common` or `misc`. Group related modules into a capability subpackage when the subject needs several modules or its own public API; keep cohesive code together rather than one file per function or class.
- Give a regular package an `__init__.py` that is empty or explicitly re-exports the package's public names, listed in `__all__`, and does nothing else.
- Public names are the supported consumer API; give internal names and modules a leading underscore.
- Make importing a module only define functions, types and constants, with no I/O, network access, environment reads into globals or logging configuration. Entry points read process state and pass values in.
- Use a native namespace package only for independently installed distributions that deliberately share one import namespace: each contributor omits `__init__.py` at the shared level and keeps it in its owned regular subpackages.
- Give a reusable library an owner-qualified import root with capabilities below it (`acme_cli.paths.search`), not unrelated top-level modules or a distribution per helper. Keep a small cohesive module a file until a real boundary warrants a subpackage.
- Give shared behaviour one implementation, in its owning repository's package. Migrate consumers through [imports](../imports/SKILL.md) and remove the superseded implementations in the same cutover.

```text
src/acme_cli/paths/
  __init__.py      # public: prepend
  search.py        # executable search
  _validation.py   # internal
```

```python
# src/acme_cli/paths/__init__.py
from acme_cli.paths.search import prepend

__all__ = ["prepend"]
```

## Check

Check that each module is named for its responsibility, exposes an explicit public API and does no I/O on import.
