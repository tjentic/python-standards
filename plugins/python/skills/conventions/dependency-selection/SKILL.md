---
name: dependency-selection
description: Use when choosing whether to add a library and which one, adding a package or consuming external code, or before writing or while reviewing general-purpose Python, such as parsing, retries or HTTP calls.
---

# Python dependency selection

Owns when to take a dependency and which libraries are chosen.

- The baseline tooling is uv, ruff, mypy and pytest in the `dev` group; [toolchain](../toolchain/SKILL.md) owns how they run.
- Choose framework and domain libraries (web, HTTP clients, databases, browser automation, data, ML) per project. Make one a standard through a decision recorded with `dev:adopting-conventions`; keep a framework-specific choice with that framework.
- Search PyPI before writing general-purpose code: a class, decorator, parser, encoder, conversion, retry loop or algorithm another project would need unchanged. Prefer a maintained dependency to reinvented code. Write it yourself only when no package does the job the way the project needs, and say so in the change.
- Choose the actively maintained candidate, with a recent release and recent commits, and among those the most widely depended on. Name the candidates compared in the change description.
- Use a maintained package even where a convention hand-writes the code, and propose correcting the convention. In review, flag hand-written general-purpose code a maintained package provides, naming the package.
- Prefer a typed dependency (`py.typed` or a stub package). Give an untyped one a recorded reason and a narrow typed boundary, keep strict mypy elsewhere, and test its data conversion and relevant failure paths. [code style](../code-style/SKILL.md) owns `Any`, casts and ignores.
- Consume external code as a managed package dependency: a published release, or a Git source pinned to a full commit for unreleased code. [toolchain](../toolchain/SKILL.md) owns uv, declarations and the lockfile. Fork when upstream changes are needed; copy, nest or submodule a repository only for a concrete reason beyond consuming the package.
- Keep external data and exceptions behind a narrow application boundary that exposes only the types and errors callers need and translates only what the application uses. [modules and exports](../modules-and-exports/SKILL.md) owns module names.

## Check

Check that a PyPI survey preceded any general-purpose code, and flag hand-written code a maintained package provides.
