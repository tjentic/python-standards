---
name: check-standards
description: Use when running check-python-standards on a project, interpreting one of its diagnostics, or adding an exception for an existing violation.
---

# check-python-standards

Run the installed command from the project you want to check. It reports mechanical source and layout findings with their paths and rule IDs.

```sh
check-python-standards --root .
check-python-standards --root . src/example/parsing.py
```

An explicit file path filters reported source findings. The checker still reads the project's import graph so it can detect cycles involving other files. Run the project's own Ruff, mypy and pytest checks alongside it. [Toolchain convention](../toolchain/SKILL.md)

| Exit code | Outcome |
| --- | --- |
| 0 | Clean check |
| 1 | Findings to review |
| 2 | Command or operational error |

An existing violation can have an exception in the project's `pyproject.toml`. Supply the exact relative path, rule and reason. A full check reports a stale exception after the violation is fixed.

```toml
[[tool.python-standards.exceptions]]
path = "legacy/reader.py"
rule = "PY009"
reason = "The currently deployed host imports this script for registration."
```

## Check

When the checker is installed, run `check-python-standards --root .` in the project under review. Use its reported path and rule ID to inspect the code. Use the project's own Ruff, mypy and pytest commands for its other checks.
