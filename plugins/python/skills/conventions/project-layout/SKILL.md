---
name: project-layout
description: Use when creating, changing or reviewing a Python project's folders, src layout, distributions, uv workspace members, executable entry points such as __main__.py, or standalone scripts.
---

# Python project layout

Owns project and distribution folders and executable entry points.

[modules and exports](../modules-and-exports/SKILL.md) owns namespaces, module boundaries and exports; [imports](../imports/SKILL.md) owns consumption. A framework's own project owns its layout.

- Put importable code under `src/<import_name>/`, and ship `py.typed`.
- Start a repository with one distribution and a regular package named for it (`price-check`, `price_check`); a deliberately shared native namespace follows [modules and exports](../modules-and-exports/SKILL.md) and the layout below. Split into a uv workspace only for a concrete reason, such as an independently consumed library or a separate deployable.
- Start a program in a `main()` exposed through `[project.scripts]` or `__main__.py`. Only the entry point reads process state (arguments, environment, configuration files); pass those values down as parameters.
- In a **script repository**, whose Python is standalone scripts a host loads by path (plugin skills, hooks and their tooling), keep the root non-packaged with `[tool.uv] package = false`, with scripts and tests where its layout puts them and no root `src/` or `py.typed`. Every other rule applies.
- In a script or mixed-language repository, put an independently consumed library under `packages/<distribution-name>/` with its own `pyproject.toml`, `src/<import_name>/`, `py.typed` and tests, as a member of the repository's uv workspace. [modules and exports](../modules-and-exports/SKILL.md) owns its responsibilities and namespace; [toolchain](../toolchain/SKILL.md) owns dependency and runtime delivery.

## File structure

`new-python-project` creates:

```text
pyproject.toml       # metadata, dependencies, tool configuration
uv.lock              # committed
.python-version      # minor version for development and CI
src/<import_name>/
  __init__.py
  py.typed
tests/
  test_<module>.py
```

A shared native namespace, in a distribution with its own `pyproject.toml` whose backend configuration [toolchain](../toolchain/SKILL.md) owns:

```text
src/acme/            # shared namespace: no __init__.py
  cli/               # this distribution's regular package
    __init__.py
    py.typed
```

A library inside a script repository:

```text
pyproject.toml       # workspace and repository tooling
uv.lock
packages/acme-cli/
  pyproject.toml     # distribution: acme-cli
  src/acme_cli/
    __init__.py
    py.typed
  tests/
```

## Check

Check that importable code sits under `src/<import_name>/` with `py.typed`, and that only `main()` reads process state.
