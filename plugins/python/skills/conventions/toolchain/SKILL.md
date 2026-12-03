---
name: toolchain
description: Use when choosing Python versions, editing pyproject.toml metadata or dependency declarations, or configuring Ruff, mypy, pytest, uv or CI checks.
---

# Python toolchain

Owns the toolchain, the Python version policy, `pyproject.toml` metadata, dependency declarations, the
verification gate and CI.

## Baseline

- uv is the one tool for installing Python, creating environments, adding and locking dependencies, running
  commands and building. No pip, pip-tools, Poetry, Pipenv or conda workflow, and no `requirements*.txt`.
  Why: one tool covers the whole lifecycle, so no project re-decides it. Source: uv docs. [bootstrap default]
- All metadata and tool configuration lives in `pyproject.toml`; no `setup.py`, `setup.cfg`, `tox.ini`,
  `pytest.ini`, `mypy.ini` or `ruff.toml`. Source: PEP 621; Packaging User Guide. [ecosystem]
- The build backend is `uv_build`, as `uv init --package` writes it. Source: uv docs. [bootstrap default]
- `requires-python = ">=X.Y"` and `.python-version` name the same minor, 3.12 or newer, and change together.
  Source: uv docs, "Python versions". [bootstrap default]
- `uv.lock` is committed, and CI installs with `uv sync --locked` so a stale lock fails. Source: uv docs,
  "Locking and syncing". [ecosystem]
- Runtime dependencies are added with `uv add` and keep the lower bound it writes; an upper bound appears only
  for a known incompatibility. Development tools sit in the PEP 735 `dev` dependency group (`uv add --dev`).
  Source: uv docs; PEP 735. [ecosystem]
- The gate runs locally and in CI on Windows and Ubuntu, and every step must pass:

  ```text
  uv sync --locked
  uv run ruff format --check
  uv run ruff check
  uv run mypy
  uv run pytest
  ```

  Source: the uv, ruff, mypy and pytest docs. [bootstrap default]
- The [project template](https://github.com/tjentic/python-standards/blob/main/src/python_standards/templates/pyproject.toml.in) is the exact Ruff, mypy and pytest configuration.
  mypy runs strict with `warn_unreachable`, `ignore-without-code` and `exhaustive-match` over source
  and tests. pytest runs strict with warnings as errors and network access disabled by pytest-socket.
  Source: ruff, mypy and pytest docs. [bootstrap default]
- A new project starts from `new-python-project`. [bootstrap default]

## House

- In a script repository ([project structure](../project-layout/SKILL.md)), mypy `files` and pytest `testpaths` name the authored script and
  test directories, and generated copies are excluded from the gate. The 3.12 floor applies to shipped scripts
  too: a `sys.version_info` guard checks `(3, 12)`, and documentation naming a minimum names 3.12.
  Tommy, 2026-10-18. [house]
- Repository-owned libraries ([project structure](../project-layout/SKILL.md)) declare build metadata and runtime dependencies in each
  package member's `pyproject.toml`; their workspace shares the root `uv.lock`. Other repositories declare
  ordinary package dependencies in their own projects and lockfiles, following [libraries](../dependency-selection/SKILL.md) for source
  selection. A Git dependency on a nested package specifies its `subdirectory`. The deployed entry point must
  use an interpreter environment containing those dependencies; a development environment or dependency
  declaration alone does not supply imports to a host-invoked script. Verify the deployed entry point on
  Windows and Linux with the producer checkout unavailable.
  Why: dependency delivery must work independently of a developer's local repositories.
  Tommy, 2026-10-27. [house]

```text
Producer: packages/acme-cli/pyproject.toml defines the installable acme-cli distribution.
Consumer: declare acme-cli using libraries' source policy; for Git, select packages/acme-cli.
Install: update uv.lock, then use uv sync --locked; the launcher uses that environment's Python.
Verify: hide the producer checkout and invoke the installed entry point on Windows and Linux.
Result: from acme_cli.paths import prepend resolves the delivered package.
```

Source: [uv dependency sources](https://docs.astral.sh/uv/concepts/projects/dependencies/#git).

## Check

For a change to the toolchain or `pyproject.toml`, check that uv is the only tool, that all configuration lives in `pyproject.toml`, that `requires-python` and `.python-version` name the same minor, that `uv.lock` is committed and CI installs with `--locked`, and that the full gate passes on Windows and Ubuntu.
