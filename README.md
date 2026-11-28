# Python standards

Use these conventions when writing or reviewing Python, run the source checker on an existing project, or start a new package with the project generator. A project can adopt this package independently of its coding agent.

## Using the conventions

The directory directly below `standards/` gives each entry its kind. A reviewer can find the review criteria in any selected standards checkout with the same glob, `standards/convention/*.md`. Choose the entries that apply to the change. [Python conventions](standards/convention/)

| Entry | Use it for |
| --- | --- |
| [Code style](standards/convention/code-style.md) | Naming, annotations, formatting and idioms |
| [Code excerpts](standards/convention/code-excerpts.md) | Quoting Python in a written explanation |
| [Dependency selection](standards/convention/dependency-selection.md) | Deciding whether to add a library and how to consume it |
| [Dispatch](standards/convention/dispatch.md) | Selecting an implementation by key or type |
| [Domain design](standards/convention/domain-design.md) | Records, values, invariants and behavior |
| [Enums](standards/convention/enums.md) | Closed choices and the data carried by each member |
| [Error handling](standards/convention/error-handling.md) | Exception types, propagation and cleanup |
| [Imports](standards/convention/imports.md) | Consuming a package's public API |
| [Modules and exports](standards/convention/modules-and-exports.md) | Module boundaries, import namespaces and public names |
| [Project layout](standards/convention/project-layout.md) | Distribution roots, workspaces and executable entry points |
| [Testing](standards/convention/testing.md) | Test layout, fixtures, naming and isolation |
| [Toolchain](standards/convention/toolchain.md) | Python versions, build metadata, dependencies and CI checks |

### Load the conventions in an agent session

Enable the `python` plugin for the project to load the full Python conventions on startup and resume. The bundled `SessionStart` hooks read the Markdown from the installed package using the packaged launcher and Python 3 on PATH. On Windows, Codex also uses the `pythonw` executable supplied with Python. They send the files in groups that fit the native hook output limit.

- **Claude Code.** Install from your registered marketplace in the intended checkout with `claude plugin install python@MARKETPLACE --scope local`, then open a session.
- **Codex.** Install from your registered marketplace. For project-only use, set `enabled = false` under `[plugins."python@MARKETPLACE"]` in the user config and `enabled = true` under the same table in the trusted project's `.codex/config.toml`. Review the plugin hooks when prompted or through `/hooks` before starting or resuming a session.

Use the existing `python:review` skill for a guided review. Teams that select individual convention files for checked-in project instructions can continue using their pinned paths. [Agent entry point](skills/review/SKILL.md)

When upgrading from the previous plugin name, change your marketplace entry and project settings from `python-standards` to `python`, then reinstall from the same repository.

During development the plugin follows commits on `main`. Give it a version and a Git tag when making a release. The Python distribution uses a fixed development version for building the terminal tools.

## Terminal tools

Install the commands from this checkout with uv.

```sh
uv tool install .
```

| Command | Use it for |
| --- | --- |
| [check-python-standards](standards/tool/check-python-standards.md) | Check an existing project and report source or layout findings. |
| [new-python-project](standards/tool/new-python-project.md) | Preview or create a typed Python package with tests and CI. |

## Contributing and learning

Maintainers use the [adopting conventions instruction](standards/instruction/adopting-conventions.md) to evaluate proposed house rules. For a sequence of Python topics and practical examples, follow the [learning path](standards/guide/learning-path.md).

## Development checks

```sh
uv sync --locked
uv run --locked ruff format --check
uv run --locked ruff check
uv run --locked mypy
uv run --locked pytest
uv run --locked check-python-standards --root .
```

## Updating plugin hooks

Edit the shared command registrations in `hooks/hooks.json`. The generated Codex configuration and its Windows helper live together in `.codex-plugin/`. From the `plugin-tools` checkout at the revision pinned in CI, run `python bundle.py /path/to/this-plugin` and commit the generated bundle. CI checks the launcher and both native manifests against that revision.
