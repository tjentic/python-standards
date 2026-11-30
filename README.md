# Python standards

Use these conventions when writing or reviewing Python, run the source checker on an existing project, or start a new package with the project generator. A project can adopt this package independently of its coding agent.

## Using the conventions

Each convention lives in full in the skill that applies it, so invoking the skill loads the whole rule. Choose the skills that apply to the change. [Python skills](plugins/python/skills/conventions/)

| Skill | Use it for |
| --- | --- |
| [`python:code-style`](plugins/python/skills/conventions/code-style/SKILL.md) | Annotations, formatting, lint policy and idioms |
| [`python:code-excerpts`](plugins/python/skills/conventions/code-excerpts/SKILL.md) | Quoting Python in a written explanation |
| [`python:dependency-selection`](plugins/python/skills/conventions/dependency-selection/SKILL.md) | Deciding whether to add a library and how to consume it |
| [`python:dispatch`](plugins/python/skills/conventions/dispatch/SKILL.md) | Selecting an implementation by key or type |
| [`python:design-checklist`](plugins/python/skills/conventions/design-checklist/SKILL.md) | What a Python design must decide: distribution, modules, types, exceptions, packages compared and tests |
| [`python:domain-design`](plugins/python/skills/conventions/domain-design/SKILL.md) | Records, values, invariants and behavior |
| [`python:enums`](plugins/python/skills/conventions/enums/SKILL.md) | Closed choices and the data carried by each member |
| [`python:error-handling`](plugins/python/skills/conventions/error-handling/SKILL.md) | Exception types, propagation and cleanup |
| [`python:imports`](plugins/python/skills/conventions/imports/SKILL.md) | Consuming a package's public API |
| [`python:modules-and-exports`](plugins/python/skills/conventions/modules-and-exports/SKILL.md) | Module boundaries, import namespaces and public names |
| [`python:naming`](plugins/python/skills/conventions/naming/SKILL.md) | PEP 8 names and builtin shadowing |
| [`python:project-layout`](plugins/python/skills/conventions/project-layout/SKILL.md) | Distribution roots, workspaces and executable entry points |
| [`python:testing`](plugins/python/skills/conventions/testing/SKILL.md) | Test layout, fixtures, naming and isolation |
| [`python:toolchain`](plugins/python/skills/conventions/toolchain/SKILL.md) | Python versions, build metadata, dependencies and CI checks |

### Load the conventions in an agent session

Enable the `python` plugin for the project. Both clients list each convention by its description and load the whole rule when the task matches it. The plugin lives at `plugins/python/`, and both manifests list its `skills/conventions/` folder. It has no hooks.

This repository and projects created by `new-python-project` select
`python@tjentic` in the native project settings. Every tjentic plugin comes
from one marketplace, `tjentic/marketplace`, at the commit it pins. This
repository publishes no marketplace of its own. For an existing project,
run `repo-standards apply .` from [plugin-template](https://github.com/tjentic/plugin-template#set-up-a-repository)
to merge the plugin and marketplace entries into the corresponding files.
[Claude project settings](.claude/settings.json) · [Codex project settings](.codex/config.toml)

- **Claude Code.** Open the trusted checkout and accept the project plugin
  installation prompt. For manual setup, run `claude plugin marketplace add tjentic/marketplace`,
  then `claude plugin install python@tjentic --scope project` in the checkout.
- **Codex.** Open a session in the trusted checkout. Codex reads the project's
  marketplace and plugin declarations and fetches the package. Start a fresh
  session. Project adoption works with an empty user plugin list. If you
  previously installed Python for your whole account, set `enabled = false`
  under `[plugins."python@tjentic"]` in the user config for project-only use.
  For a manual install, run `codex plugin marketplace add tjentic/marketplace`
  then `codex plugin add python@tjentic`.

New plugins are registered in
[`plugins.toml`](https://github.com/tjentic/marketplace/blob/main/plugins.toml)
in `tjentic/marketplace`.

Use the convention skill for the subject at hand, such as `python:imports`. For a PR or working change, use [the shared `dev:review` skill](https://github.com/tjentic/dev-standards) to review the whole change against its adopted standards. Teams that select individual convention files for checked-in project instructions can pin each skill's `SKILL.md` path instead.

When upgrading from the old per-repository marketplace (`python@tjentic-python`), run `repo-standards apply .` to replace it with `python@tjentic`, then reinstall from `tjentic/marketplace`.

The marketplace pins the commit each client installs, and a merge to `main` here moves that pin. Give the plugin a version and a Git tag when making a release. The Python distribution uses a fixed development version for building the terminal tools.

## Labels

The conventions preserve the origin of a rule with three labels.

| Label | Meaning |
| --- | --- |
| `ecosystem` | Established Python practice, supported by a cited source such as a PEP or the Python documentation. |
| `bootstrap default` | A choice the maintainer adopted among reasonable alternatives. The original baseline was adopted on 17 October 2026. |
| `house` | A maintainer decision grounded in project experience. |

## Terminal tools

Install the commands from this checkout with uv.

```sh
uv tool install .
```

| Command | Use it for |
| --- | --- |
| `check-python-standards` | Check an existing project and report source or layout findings. |
| `new-python-project` | Preview or create a typed Python package with tests and CI. |

### check-python-standards

Run the installed command from the project you want to check. It reports mechanical source and layout findings with their paths and rule IDs.

```sh
check-python-standards --root .
check-python-standards --root . src/example/parsing.py
```

An explicit file path filters reported source findings. The checker still reads the project's import graph so it can detect cycles involving other files. Run the project's own Ruff, mypy and pytest checks alongside it. [Toolchain convention](plugins/python/skills/conventions/toolchain/SKILL.md)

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

### new-python-project

Run the installed command from an existing parent directory. Preview the files first, then create the project.

```sh
new-python-project --destination . --name demo-tool --python 3.12 --dry-run
new-python-project --destination . --name demo-tool --python 3.12
cd demo-tool
uv sync
```

The command creates a new directory. An existing destination with the requested project name causes creation to stop. The new package includes a typed `src/` tree, a pytest import check, a CI workflow, and project instructions in `AGENTS.md`, which a regular `CLAUDE.md` imports with `@AGENTS.md`. Commit the generated lockfile with the project. [Project layout](plugins/python/skills/conventions/project-layout/SKILL.md) · [Toolchain](plugins/python/skills/conventions/toolchain/SKILL.md)

The scaffold declares the Python contributor plugin in both native project plugin sections. The generator reads the plugin list in the [tjentic marketplace](https://github.com/tjentic/marketplace) to select contributor plugins (`<name>@tjentic`) from the planned files, and installs its pinned repository standards workflow. It needs network access to fetch that list. CI checks selections again as the repository changes. [Repository setup](https://github.com/tjentic/plugin-template#set-up-a-repository)

Repeat `--select PLUGIN` to add a plugin that no planned file selects, using its plain name from the marketplace, such as `--select learning`.

## Contributing and learning

To propose or change a shared convention, use the `dev:adopting-conventions` skill from [dev-standards](https://github.com/tjentic/dev-standards). Record an accepted rule in the convention skill that owns the subject. For a sequence of Python topics and practical examples, follow the [learning path](standards/guide/learning-path.md).

## Development checks

```sh
uv sync --locked
uv run --locked ruff format --check
uv run --locked ruff check
uv run --locked mypy
uv run --locked pytest
uv run --locked check-python-standards --root .
```
