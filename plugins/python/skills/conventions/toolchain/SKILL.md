---
name: toolchain
description: Use when editing or reviewing pyproject.toml metadata or dependencies, choosing Python versions, or configuring Ruff, mypy, pytest, uv or Python CI.
---

# Python toolchain

Owns the toolchain, the Python version policy, `pyproject.toml` metadata, dependency declarations, the verification gate and CI.

- Use uv alone to install Python, create environments, add and lock dependencies, run commands and build.
- Keep all metadata and tool configuration in `pyproject.toml`.
- Build with `uv_build`, as `uv init --package` writes it.
- Set `requires-python = ">=X.Y"` and `.python-version` to the same minor, 3.12 or newer, and change them together.
- Commit `uv.lock`; CI installs with `uv sync --locked`.
- Add runtime dependencies with `uv add`, keeping the lower bound it writes; add an upper bound only for a known incompatibility. Put development tools in the PEP 735 `dev` group (`uv add --dev`).
- Pass every step of the gate locally and in CI on Windows and Ubuntu:

  ```text
  uv sync --locked
  uv run ruff format --check
  uv run ruff check
  uv run mypy
  uv run pytest
  ```

- Use the [project template](https://github.com/tommystandards/python-standards/blob/main/src/python_standards/templates/pyproject.toml.in)'s Ruff, mypy and pytest configuration exactly: strict mypy with `warn_unreachable`, `ignore-without-code` and `exhaustive-match` over source and tests, and pytest as [testing](../testing/SKILL.md) configures it.
- Start a new project with `new-python-project`.
- In a script repository ([project layout](../project-layout/SKILL.md)), point mypy `files` and pytest `testpaths` at the authored script and test directories and exclude generated copies from the gate. Shipped scripts keep the 3.12 floor: a `sys.version_info` guard checks `(3, 12)`, and documentation naming a minimum names 3.12.
- Declare a repository-owned library's ([project layout](../project-layout/SKILL.md)) build metadata and runtime dependencies in its member `pyproject.toml`, sharing the workspace's root `uv.lock`. Other repositories declare it as an ordinary package dependency in their own project and lockfile, sourced per [dependency selection](../dependency-selection/SKILL.md). Give a Git dependency on a nested package its `subdirectory`.
- Run a deployed entry point in an interpreter environment that contains its dependencies, and verify it on Windows and Linux with the producer checkout unavailable.

## Check

Check that the metadata lives in `pyproject.toml`, the lockfile is current and the gate passes on both platforms.
