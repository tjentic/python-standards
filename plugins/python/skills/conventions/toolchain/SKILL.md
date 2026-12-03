---
name: toolchain
description: Use when choosing Python versions, editing pyproject.toml metadata or dependency declarations, or configuring Ruff, mypy, pytest, uv or CI checks.
---

# Python toolchain

Owns the toolchain, the Python version policy, `pyproject.toml` metadata, dependency declarations, the verification gate and CI.

- uv is the only tool for installing Python, creating environments, adding and locking dependencies, running commands and building; pip, pip-tools, Poetry, Pipenv, conda and `requirements*.txt` have no place in the workflow.
- All metadata and tool configuration lives in `pyproject.toml`, so `setup.py`, `setup.cfg`, `tox.ini`, `pytest.ini`, `mypy.ini` and `ruff.toml` do not exist.
- The build backend is `uv_build`, as `uv init --package` writes it.
- `requires-python = ">=X.Y"` and `.python-version` name the same minor, 3.12 or newer, and change together.
- `uv.lock` is committed, and CI installs with `uv sync --locked`.
- Runtime dependencies are added with `uv add` and keep the lower bound it writes; an upper bound appears only for a known incompatibility. Development tools sit in the PEP 735 `dev` group (`uv add --dev`).
- The gate runs locally and in CI on Windows and Ubuntu, and every step passes:

  ```text
  uv sync --locked
  uv run ruff format --check
  uv run ruff check
  uv run mypy
  uv run pytest
  ```

- The [project template](https://github.com/tjentic/python-standards/blob/main/src/python_standards/templates/pyproject.toml.in) is the exact Ruff, mypy and pytest configuration. mypy runs strict with `warn_unreachable`, `ignore-without-code` and `exhaustive-match` over source and tests. pytest runs strict with warnings as errors and network access disabled by pytest-socket.
- A new project starts from `new-python-project`.
- In a script repository ([project structure](../project-layout/SKILL.md)), mypy `files` and pytest `testpaths` name the authored script and test directories, and generated copies are excluded from the gate. The 3.12 floor applies to shipped scripts: a `sys.version_info` guard checks `(3, 12)`, and documentation naming a minimum names 3.12.
- Repository-owned libraries ([project structure](../project-layout/SKILL.md)) declare build metadata and runtime dependencies in each package member's `pyproject.toml`; their workspace shares the root `uv.lock`. Other repositories declare ordinary package dependencies in their own projects and lockfiles, following [libraries](../dependency-selection/SKILL.md) for source selection. A Git dependency on a nested package specifies its `subdirectory`.
- The deployed entry point uses an interpreter environment containing its dependencies, since a development environment or declaration alone does not supply imports to a host-invoked script. Verify it on Windows and Linux with the producer checkout unavailable.

```text
Producer: packages/acme-cli/pyproject.toml defines the installable acme-cli distribution.
Consumer: declare acme-cli using libraries' source policy; for Git, select packages/acme-cli.
Install: update uv.lock, then use uv sync --locked; the launcher uses that environment's Python.
Verify: hide the producer checkout and invoke the installed entry point on Windows and Linux.
Result: from acme_cli.paths import prepend resolves the delivered package.
```

## Check

Check that the metadata lives in `pyproject.toml`, the lockfile is current and the gate passes on both platforms.
