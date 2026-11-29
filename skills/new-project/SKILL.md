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

The generator uses the shared standards catalog to select contributor plugins from the planned files and installs its pinned repository standards workflow. CI checks selections again as the repository changes. [Repository setup](https://github.com/tjentic/plugin-template#set-up-a-repository)

Pass `--catalog PATH` to generate a project with your own policy. The generator copies that catalog into the new repository for CI. Repeat `--select ENTRY` for additional explicit selections.
