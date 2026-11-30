---
name: project-layout
description: Use when creating or changing a Python project's folders, distributions, workspaces or executable entry points.
---

# Python project layout

Owns project and distribution folders and executable entry points. [modules](../modules-and-exports/SKILL.md) owns code namespaces,
module boundaries and exports; [imports](../imports/SKILL.md) owns consumption. Framework-specific layouts belong to their own projects or packages.

## Baseline

- Importable code lives under `src/<import_name>/`, so tests and tools run against the installed package rather
  than the working directory. Enforced by `PY002`. Source: Packaging User Guide, "src layout vs flat layout"; `uv init --package`.
  [ecosystem]
- A repository starts with one distribution and a regular import package named for it (distribution
  `price-check`, package `price_check`). A deliberately shared native namespace follows [modules](../modules-and-exports/SKILL.md)
  and the layout exception below. Enforced by `PY004`. Split into a uv workspace only for a concrete reason, such as an
  independently consumed library or a separate deployable. Source: uv workspaces docs. [bootstrap default]
- The package ships `py.typed`, so consumers and its own tests see its annotations. Enforced by `PY003`. Source: PEP 561. [ecosystem]
- A program starts in a `main()` function exposed through `[project.scripts]` or `__main__.py`. Only the entry
  point reads process state (arguments, environment, configuration files); everything below takes those values
  as parameters. Enforced for environment and arguments by `PY016`. Source: Packaging User Guide, "Entry points". [bootstrap default]

## House

- A **script repository**, whose Python is standalone scripts that a host loads by path (agent plugin skills,
  hooks and their tooling), keeps its root non-packaged with `[tool.uv] package = false`. Scripts and their
  tests stay where the repository's layout puts them; the root needs no `src/` or `py.typed`. Enforced by `PY005`. An independently
  consumed library can live in a package member below. Every other rule applies.
  Why: the host runs each file in place, so moving it into a package breaks loading. Tommy, 2026-10-18. [house]
- A script or mixed-language repository exposes an independently consumed Python library under
  `packages/<distribution-name>/`, with its own `pyproject.toml`, `src/<import_name>/`, `py.typed` and tests.
  Use a uv workspace for members within the owner repository. [modules](../modules-and-exports/SKILL.md) owns their responsibilities
  and namespaces; [build and tooling](../toolchain/SKILL.md) owns dependency and runtime delivery. Enforced by `PY006`.
  Why: host scripts and installable libraries need distinct project roots in the same repository.
  Tommy, 2026-10-27. [house]

## File structure

```text
pyproject.toml       # metadata, dependencies, ruff, mypy and pytest configuration
uv.lock              # committed
.python-version      # the minor version development and CI use
src/
  <import_name>/
    __init__.py
    py.typed
tests/
  test_<module>.py   # testing
```

This is the tree `new-python-project` creates. Modules and subpackages are added as the project needs them.

When [modules](../modules-and-exports/SKILL.md) selects a shared native namespace, the distribution's source layout is instead:

```text
src/acme/                 # shared namespace: no __init__.py
  cli/                    # this distribution's owned regular package
    __init__.py
    py.typed
```

The distribution still has its own `pyproject.toml`; [build and tooling](../toolchain/SKILL.md) owns the backend configuration for
that import root. This optional layout does not change the regular-package scaffold default.

For example, a script repository can contain an independently installable CLI library:

```text
pyproject.toml                         # workspace and repository tooling
uv.lock
packages/acme-cli/
  pyproject.toml                       # distribution: acme-cli
  src/acme_cli/
    __init__.py
    py.typed
  tests/
```

[modules](../modules-and-exports/SKILL.md) defines the capability hierarchy inside `acme_cli`; [imports](../imports/SKILL.md) defines its use.
Sources: [PyPA src layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
and [uv workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/).

## Check

For a layout, dependency or packaging change, check the consuming interpreter, build metadata and lockfile. [Dependency selection](../dependency-selection/SKILL.md) · [Toolchain](../toolchain/SKILL.md)
