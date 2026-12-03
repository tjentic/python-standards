---
name: modules-and-exports
description: Use when dividing Python code into modules and packages, naming them, or choosing what each exposes.
---

# Python modules and exports

Owns how our code is divided into named modules and packages and what each exposes.

[project structure](../project-layout/SKILL.md) owns distribution roots and source/test folders; [build and tooling](../toolchain/SKILL.md) owns building and delivering packages.

- A module is a Python file; a package groups modules under a qualified name; a distribution is the installable artifact and can contain a package hierarchy. Adding a module needs no new distribution.
- Name a module for its responsibility (`retry`, `paths`; a bucket name such as `utils`, `helpers`, `common` or `misc` says nothing). Group related modules into a capability subpackage when the subject needs several modules or its own public API; keep cohesive code together rather than one file per function or class.
- Regular packages contain `__init__.py`, empty or explicitly re-exporting the package's public names and listing them in `__all__`. It runs no setup and does not collect every descendant's symbols.
- Public names are the supported consumer API. Internal names and modules take a leading underscore.
- Importing a module defines functions, types and constants without I/O, network access, environment reads into globals or logging configuration. Entry points obtain process state and pass values into the implementation.
- Native namespace packages are for independently installed distributions that deliberately contribute portions of one import namespace. Every contributor omits `__init__.py` at the shared level; owned regular subpackages keep theirs. Nested folders alone do not need one.
- A reusable library has an owner-qualified import root with capabilities below it (`acme_cli.paths.search`), not unrelated top-level `paths` and `search` modules or a distribution per helper. A small cohesive module stays a file until a real boundary warrants a subpackage.
- Shared behaviour has one authored implementation in its responsible repository. Put its API in that owner's package, migrate consumers through [imports](../imports/SKILL.md), and remove the superseded implementations in the same cutover.

```text
packages/acme-cli/                 # one installable distribution owned by CLI
  pyproject.toml
  src/acme_cli/
    __init__.py
    py.typed
    paths/
      __init__.py                 # explicit public path API
      search.py                   # executable-search behaviour
      _validation.py              # internal path checks, when needed
  tests/
    paths/test_search.py
```

```python
# src/acme_cli/paths/__init__.py
from acme_cli.paths.search import prepend

__all__ = ["prepend"]

# Another package consumes the public capability, not _validation.py.
from acme_cli.paths import prepend
```

## Check

Check that each module is named for its responsibility, exposes an explicit public API and does no I/O on import.
