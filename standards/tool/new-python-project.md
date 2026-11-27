# new-python-project

Run the installed command from an existing parent directory. Preview the files first, then create the project.

```sh
new-python-project --destination . --name demo-tool --python 3.12 --dry-run
new-python-project --destination . --name demo-tool --python 3.12
cd demo-tool
uv sync
```

The command creates a new directory. An existing destination with the requested project name causes creation to stop. The new package includes a typed `src/` tree, a pytest import check, a CI workflow, and project instructions shared through a relative `CLAUDE.md` symlink to `AGENTS.md`. Commit the generated lockfile with the project. [Project layout](../convention/project-layout.md) · [Toolchain](../convention/toolchain.md)
