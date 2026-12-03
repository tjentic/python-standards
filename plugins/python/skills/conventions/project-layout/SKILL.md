---
name: project-layout
description: Use when creating or changing a Python project's folders, distributions, workspaces or executable entry points.
---

# Python project layout

Owns project and distribution folders and executable entry points.

[modules](../modules-and-exports/SKILL.md) owns code namespaces, module boundaries and exports; [imports](../imports/SKILL.md) owns consumption. Framework-specific layouts belong to their own projects.

- Importable code lives under `src/<import_name>/`.
- A repository starts with one distribution and a regular import package named for it (distribution `price-check`, package `price_check`). A deliberately shared native namespace follows [modules](../modules-and-exports/SKILL.md) and the layout below. Split into a uv workspace only for a concrete reason, such as an independently consumed library or a separate deployable.
- The package ships `py.typed`.
- A program starts in a `main()` function exposed through `[project.scripts]` or `__main__.py`. Only the entry point reads process state (arguments, environment, configuration files); everything below takes those values as parameters.
- A **script repository**, whose Python is standalone scripts a host loads by path (agent plugin skills, hooks and their tooling), keeps its root non-packaged with `[tool.uv] package = false`. Scripts and their tests stay where the repository's layout puts them; the root needs no `src/` or `py.typed`. Every other rule applies.
- A script or mixed-language repository puts an independently consumed Python library under `packages/<distribution-name>/`, with its own `pyproject.toml`, `src/<import_name>/`, `py.typed` and tests, and uses a uv workspace for members within the owner repository. [modules](../modules-and-exports/SKILL.md) owns their responsibilities and namespaces; [build and tooling](../toolchain/SKILL.md) owns dependency and runtime delivery.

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

This is the tree `new-python-project` creates. A shared native namespace instead uses:

```text
src/acme/                 # shared namespace: no __init__.py
  cli/                    # this distribution's owned regular package
    __init__.py
    py.typed
```

The distribution keeps its own `pyproject.toml`; [build and tooling](../toolchain/SKILL.md) owns the backend configuration for that import root.

A script repository can contain an independently installable CLI library:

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

## Check

Check the consuming interpreter, build metadata and lockfile. [Dependency selection](../dependency-selection/SKILL.md) · [Toolchain](../toolchain/SKILL.md)
