---
name: dependency-selection
description: Use before writing general-purpose Python code, when deciding whether to add a library and which one, and when consuming a dependency.
---

# Python dependency selection

Owns when to take a dependency and which libraries are chosen.

- The baseline tooling is uv, ruff, mypy and pytest, all in the `dev` group; [build and tooling](../toolchain/SKILL.md) owns how they run.
- Framework and domain libraries (web, HTTP clients, databases, browser automation, data and ML) are chosen per project. One becomes a standard through a decision recorded with `dev:adopting-conventions`; a choice specific to one framework belongs with that framework.
- Search PyPI before writing general-purpose code: a class, decorator, parser, encoder, conversion, retry loop or algorithm that another project would need unchanged. A dependency is not a cost to minimise; reinvented code is. Write it yourself only when the survey finds no package that does the job the way the project needs, and say so in the change.
- Survey the candidates before choosing. Choose the actively maintained one, with a recent release and recent commits, and among those the most widely depended on. Name the candidates compared in the change description.
- Hand-written code in a convention does not override these rules. When a maintained package provides it, use the package and propose correcting the convention. In review, hand-written general-purpose code that a maintained package provides is a finding; name the package.
- Prefer a dependency with type information (`py.typed` or a stub package). An untyped dependency needs a recorded reason and a narrow typed boundary; keep strict mypy elsewhere and test data conversion and relevant failure paths. [style](../code-style/SKILL.md) owns `Any`, casts and specific ignores.
- Consume an external implementation as a managed package dependency. Prefer a published release; when unreleased code is needed, pin the Git source to a full immutable commit. [build and tooling](../toolchain/SKILL.md) owns uv, declarations and the lockfile. Fork when upstream changes are necessary; copying or nesting a repository, or using a submodule, needs a concrete reason beyond consuming the package.
- Keep external data and exceptions behind a narrow application boundary that exposes the types and errors its callers need, with only the translation the application uses. [modules](../modules-and-exports/SKILL.md) owns module naming; `client.py` for external calls, `auth.py` for session handling and `source.py` for collection policy are examples, not a required layout.

```text
An existing collector fits, but the needed fix is unreleased and its package is untyped:
1. Record why it is suitable, including maintenance and the typing limitation.
2. Declare its Git dependency at the full commit in pyproject.toml and update uv.lock.
3. Convert its records and exceptions at the application's typed boundary.
4. Test conversion and request failures; run strict mypy on the application.
```

## Check

Check that a PyPI survey preceded any general-purpose code, and flag hand-written code that a maintained package provides.
