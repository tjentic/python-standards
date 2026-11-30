# Python standards

Use these conventions when writing or reviewing Python, run the source checker on an existing project, or start a new package with the project generator. A project can adopt this package independently of its coding agent.

## Using the conventions

Each convention lives in full in the skill that applies it, so invoking the skill loads the whole rule. Choose the skills that apply to the change. [Python skills](skills/)

| Skill | Use it for |
| --- | --- |
| [`python:code-style`](skills/code-style/SKILL.md) | Annotations, formatting, lint policy and idioms |
| [`python:code-excerpts`](skills/code-excerpts/SKILL.md) | Quoting Python in a written explanation |
| [`python:dependency-selection`](skills/dependency-selection/SKILL.md) | Deciding whether to add a library and how to consume it |
| [`python:dispatch`](skills/dispatch/SKILL.md) | Selecting an implementation by key or type |
| [`python:domain-design`](skills/domain-design/SKILL.md) | Records, values, invariants and behavior |
| [`python:enums`](skills/enums/SKILL.md) | Closed choices and the data carried by each member |
| [`python:error-handling`](skills/error-handling/SKILL.md) | Exception types, propagation and cleanup |
| [`python:imports`](skills/imports/SKILL.md) | Consuming a package's public API |
| [`python:modules-and-exports`](skills/modules-and-exports/SKILL.md) | Module boundaries, import namespaces and public names |
| [`python:naming`](skills/naming/SKILL.md) | PEP 8 names and builtin shadowing |
| [`python:project-layout`](skills/project-layout/SKILL.md) | Distribution roots, workspaces and executable entry points |
| [`python:testing`](skills/testing/SKILL.md) | Test layout, fixtures, naming and isolation |
| [`python:toolchain`](skills/toolchain/SKILL.md) | Python versions, build metadata, dependencies and CI checks |

### Load the conventions in an agent session

Enable the `python` plugin for the project to load the full Python conventions on startup and resume. The bundled `SessionStart` hooks read the convention skills from the installed package using the packaged launcher and Python 3 on PATH. On Windows, Codex also uses the `pythonw` executable supplied with Python. They send the skills' text in groups that fit the native hook output limit.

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
  marketplace and plugin declarations and fetches the package. Once it appears
  in `/hooks`, review the Python hooks and start a fresh session. Project
  adoption works with an empty user plugin list. If you previously installed
  Python for your whole account, set `enabled = false` under
  `[plugins."python@tjentic"]` in the user config for project-only use.
  For a manual install, run `codex plugin marketplace add tjentic/marketplace`
  then `codex plugin add python@tjentic`.
  If a marketplace refresh marks a hook as modified, review the new package.

New plugins are registered in
[`plugins.toml`](https://github.com/tjentic/marketplace/blob/main/plugins.toml)
in `tjentic/marketplace`.

Use the convention skill for the subject at hand, such as `python:imports`. For a PR or working change, use [the shared `dev:review` skill](https://github.com/tjentic/dev-standards) to review the whole change against its adopted standards. Teams that select individual convention files for checked-in project instructions can pin each skill's `SKILL.md` path instead.

When upgrading from the old per-repository marketplace (`python@tjentic-python`), run `repo-standards apply .` to replace it with `python@tjentic`, then reinstall from `tjentic/marketplace`.

The marketplace pins the commit each client installs, and a merge to `main` here moves that pin. Give the plugin a version and a Git tag when making a release. The Python distribution uses a fixed development version for building the terminal tools.

## Terminal tools

Install the commands from this checkout with uv.

```sh
uv tool install .
```

| Command | Use it for |
| --- | --- |
| [check-python-standards](skills/check-standards/SKILL.md) (`python:check-standards`) | Check an existing project and report source or layout findings. |
| [new-python-project](skills/new-project/SKILL.md) (`python:new-project`) | Preview or create a typed Python package with tests and CI. |

## Contributing and learning

Maintainers use the [adopting conventions skill](skills/adopting-conventions/SKILL.md) to evaluate proposed house rules. For a sequence of Python topics and practical examples, follow the [learning path](standards/guide/learning-path.md).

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
