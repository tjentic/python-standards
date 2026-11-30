---
name: new-project
description: Use when starting a new Python package with the new-python-project generator.
---

# new-python-project

Run the installed command from an existing parent directory. Preview the files first, then create the project.

```sh
new-python-project --destination . --name demo-tool --python 3.12 --dry-run
new-python-project --destination . --name demo-tool --python 3.12
cd demo-tool
uv sync
```

The command creates a new directory. An existing destination with the requested project name causes creation to stop. The new package includes a typed `src/` tree, a pytest import check, a CI workflow, and project instructions shared through a relative `CLAUDE.md` symlink to `AGENTS.md`. Commit the generated lockfile with the project. [Project layout](../project-layout/SKILL.md) · [Toolchain](../toolchain/SKILL.md)

The scaffold declares the Python contributor plugin in both native project plugin sections. To receive the conventions in a session, complete the host installation and hook trust steps. [Agent setup](https://github.com/tjentic/python-standards#load-the-conventions-in-an-agent-session)

The generator reads the plugin list in the [tjentic marketplace](https://github.com/tjentic/marketplace) to select contributor plugins (`<name>@tjentic`) from the planned files, and installs its pinned repository standards workflow. It needs network access to fetch that list. CI checks selections again as the repository changes. [Repository setup](https://github.com/tjentic/plugin-template#set-up-a-repository)

Repeat `--select PLUGIN` to add a plugin that no planned file selects, using its plain name from the marketplace, such as `--select learning`.
