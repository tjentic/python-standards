# Python standards

Python engineering conventions, a source checker and a project template. Use the checker on an existing repository or start a new package with the template. The tools run from a normal terminal or CI and the written standards are available to developers and agents.

## Use the tools

From this checkout, install the tools into an isolated environment with uv.

```sh
uv tool install .
```

From the project you want to check, run:

```sh
check-python-standards --root .
check-python-standards --root . src/example/parsing.py
```

An explicit path filters the reported diagnostics and retains whole-project analysis for import cycles. A clean check exits with 0, violations with 1, and an operational error with 2. Run Ruff and mypy alongside the source checker. An existing issue can be baselined with an exact relative path, rule and reason. A full check reports a stale exception.

```toml
[[tool.python-standards.exceptions]]
path = "legacy/reader.py"
rule = "PY009"
reason = "The currently deployed host imports this script for registration."
```

From a directory where you want to create a new project:

```sh
new-python-project --destination . --name demo-tool --python 3.12 --dry-run
new-python-project --destination . --name demo-tool --python 3.12
cd demo-tool
uv sync
```

Commit the new project's lockfile. Its template includes a typed `src/` package, tests and CI. The generated project owns those files.

## Scope

Choose a topic directly. These conventions are shared across Python projects. Framework-specific layouts and libraries belong with the projects or packages that use them.

| Working on | Read |
| --- | --- |
| Packaging, versions and dependency choices | [Build](standards/build.md) · [Libraries](standards/libraries.md) |
| File layout and public APIs | [Project structure](standards/structure.md) · [Modules](standards/modules.md) · [Imports](standards/imports.md) |
| Modelling and behavior | [Domain design](standards/domain-design.md) · [Enums](standards/enums.md) · [Dispatch](standards/dispatch.md) |
| Writing, testing and explaining code | [Style](standards/style.md) · [Errors](standards/errors.md) · [Testing](standards/testing.md) · [Explanations](standards/explanation.md) |

Claude Code and Codex can use this repository as an optional plugin. Its single skill links both agents to these same guides. The Python commands can be installed independently. [Agent entry point](skills/apply-python-standards/SKILL.md)

## Recording a decision

The guides distinguish established Python practice (`ecosystem`), an adopted choice among reasonable alternatives (`bootstrap default`), and Tommy's project-tested decisions (`house`). Tommy adopted the baseline on 17 October 2026. When proposing a new convention, describe the recurring problem, the alternatives and the evidence. Record an agreed house rule in the topic it affects, with the rationale and source. Where a check can enforce it reliably, add a diagnostic and an example.

Edit the relevant guide to change a rule. Update the checker when the rule has a diagnostic, or the project template when it changes the files a new project should receive. [Checker](src/python_standards/checker.py) · [Project template](src/python_standards/templates/pyproject.toml.in)

## Development checks

```sh
uv sync --locked
uv run --locked ruff format --check
uv run --locked ruff check
uv run --locked mypy
uv run --locked pytest
uv run --locked check-python-standards --root .
```
