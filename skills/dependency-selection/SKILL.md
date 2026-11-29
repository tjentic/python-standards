---
name: dependency-selection
description: Use before writing general-purpose Python code, when deciding whether to add a library and which one, and when consuming a dependency.
---

# Python dependency selection

Owns when to take a dependency and which libraries are chosen. It is
not a catalogue: a library appears here only once Tommy standardises on it.

## Baseline

- The baseline tooling is uv, ruff, mypy and pytest, all in the `dev` group; [build and tooling](../toolchain/SKILL.md) owns how they run.
  [bootstrap default]
- Framework and domain libraries (web, HTTP clients, databases, browser automation, data and ML) are chosen per
  project. One becomes a standard only through [recording a decision](../adopting-conventions/SKILL.md); a choice specific to one framework belongs with that framework.

## House

- Search PyPI before writing any general-purpose code: a class, decorator, parser, encoder, conversion,
  retry loop or algorithm that another project would need unchanged. Write it yourself only when the survey
  finds no package that does the job the way the project needs, and say so in the change. A dependency is
  not a cost to minimise; reinvented code is. Why: the package is tested by everyone who uses it, and the
  project keeps only its own logic. Tommy, 2026-11-29, after hand-written Rust duplicated maintained crates.
  [house]
- Survey the candidates on PyPI before choosing; never take the first package found. Choose the one that is
  actively maintained, with a recent release and recent commits, and among those the one most widely depended
  on. Name the candidates compared in the change description. Why: the first candidate found can be dormant
  while a maintained alternative exists. Tommy, 2026-11-29. [house]
- Code a convention shows by hand does not override these rules. When a maintained package provides it, use
  the package and propose correcting the convention. In review, hand-written general-purpose code that a
  maintained package provides is a finding; name the package. Tommy, 2026-11-29. [house]
- Prefer type information (`py.typed` or a stub package).
  An untyped dependency needs a recorded reason and a narrow typed boundary; keep strict mypy elsewhere and
  test data conversion and relevant failure paths. [style](../code-style/SKILL.md) owns `Any`, casts and specific ignores.
  Why: useful implementations can lack typing without justifying untyped application code. [house]
- Consume an external implementation as a managed package dependency. Prefer a suitable published release;
  when unreleased code is needed, pin the Git source to a full immutable commit. [build and tooling](../toolchain/SKILL.md) owns uv,
  declarations and the lockfile. Fork when upstream changes are necessary; copying or nesting a repository,
  or using a submodule, needs a concrete reason beyond consuming the package.
  Why: keep upstream code separately maintained and dependency resolution reproducible. [house]
- Keep external data and exceptions behind a narrow application boundary that exposes the types and errors
  its callers need. Add only the translation the application uses. [modules](../modules-and-exports/SKILL.md) owns module naming:
  `client.py` can own external calls, `auth.py` session handling, and `source.py` collection policy when those
  responsibilities exist; these filenames are examples, not a mandatory layout.
  Why: replace or upgrade the dependency without spreading its contracts through application logic. [house]

The maintainer adopted these rules on 26 October 2026 after integrating an untyped
dependency that needed an unreleased fix. [uv Git dependency documentation](https://docs.astral.sh/uv/concepts/projects/dependencies/#git)

```text
An existing collector fits, but the needed fix is unreleased and its package is untyped:
1. Record why it is suitable, including maintenance and the typing limitation.
2. Declare its Git dependency at the full commit in pyproject.toml and update uv.lock.
3. Convert its records and exceptions at the application's typed boundary.
4. Test conversion and request failures; run strict mypy on the application.
Result: application callers use application types; the external repository is not copied into the project.
```

## Check

Before writing general-purpose code (a class, decorator, parser, conversion or algorithm another project would need unchanged), search PyPI and survey the candidates. In review, flag hand-written code that a maintained package provides.
