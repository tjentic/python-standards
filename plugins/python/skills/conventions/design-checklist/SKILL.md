---
name: design-checklist
description: Use when writing or reviewing the design of a Python change, to check that it decides the distribution, modules, types, protocols, exceptions, dependencies and tests before any code.
---

# Python design checklist

Owns what a design for Python code must decide. `design:levels` says which work needs a design, and `design:approach` says what every design contains and how much of this list a design at each level answers. Answer each decision below in the design, never in the requirements, or say why it doesn't apply. Each answer follows the Python convention linked beside it, and the label at the end of an item is the label that convention gives the rule.

Why: these decisions are costly to change once code exists. A design that leaves them open is reviewed against them later, at higher cost. Source: [TJentic plan, design before code](https://github.com/tjentic/tjentic/blob/c2f9be2068cc75fd391bb37cea39e891c21beec3/plans/migration/PLAN.md#design-before-code-in-every-project) (Tommy, 2026-11-30).

## Agreed

### Structure

- **Distribution.** State whether the change lives in the existing distribution, a new one, or a package member of a workspace. A new distribution or workspace needs a concrete reason, such as an independently consumed library or a separate deployable. Why: a distribution is the unit that is installed and versioned, and adding a module needs no new one. Source: [project layout](../project-layout/SKILL.md); [modules and exports](../modules-and-exports/SKILL.md). [bootstrap default]
- **Modules.** List each new module and package with one sentence on what it owns, named for its responsibility and grouped below the owner-qualified import root. Say whether any module is a `utils`, `helpers`, `common` or `misc` bucket, and name it for its responsibility instead. Why: a bucket name says nothing about what the module does. Source: [modules and exports](../modules-and-exports/SKILL.md). [bootstrap default] [house]
- **Public API.** List the names each package exposes, as its `__all__` would. Say which names are internal, with a leading underscore. Why: the public names are the supported consumer API. Source: [modules and exports](../modules-and-exports/SKILL.md). [ecosystem]
- **Entry point and I/O.** Say where the program starts and what it reads from the process: arguments, environment, configuration, the clock. Say whether any module other than the entry point reads them, and whether importing any module does I/O. Why: the same module must be reusable by another process and by isolated tests. Source: [project layout](../project-layout/SKILL.md); [modules and exports](../modules-and-exports/SKILL.md). [bootstrap default]
- **Dependency direction.** Say which module depends on which, lower-level first. Say where a cycle could arise and which module owns the shared contract that removes it. Why: a cycle hidden by a function-level import is still a cycle. Source: [imports](../imports/SKILL.md). [bootstrap default]

### Types

- **Records and values.** For each record that crosses a function boundary, give the class (normally a dataclass), whether it is a frozen value or a mutable record with identity, and the invariant it carries and where it is checked. Why: the type then carries the invariant, and callers need not re-validate. Source: [domain design](../domain-design/SKILL.md). [bootstrap default]
- **Closed choices.** List each closed set of choices as an enum, with the data that varies per member on the member. Why: adding a member is then one edit. Source: [enums](../enums/SKILL.md). [ecosystem] [house]
- **Dispatch.** Say where behaviour is chosen by a key or type: one module per member with the same function names, a `Protocol` that types them, and a table that selects the implementation once at the entry point. Why: one decision point means a fix to one variant cannot silently skip another. Source: [dispatch](../dispatch/SKILL.md). [house]
- **Behaviour owner.** For each operation, name the type that owns it when it depends on that type's data or invariants, and use a module-level function for a stateless operation on standard-library or third-party objects. Why: behaviour belongs with its real owner. Source: [domain design](../domain-design/SKILL.md). [house]
- **Open modelling choices.** Domain design records no convention for entities, aggregates, layers or persistence mapping. Where the change needs one, state the choice and its reason in the design as a new decision. Propose it through `dev:adopting-conventions` when other projects need it. Why: an unrecorded choice made silently becomes a convention by accident. Source: [domain design](../domain-design/SKILL.md). [house]

### Boundaries

- **Adapters.** For each external system, name the module that owns the connection, the lookups and the serialisation, and the typed values and errors it exposes to callers. Domain values pass to it directly. Why: the dependency can be replaced without spreading its contracts through application logic. Source: [domain design](../domain-design/SKILL.md); [dependency selection](../dependency-selection/SKILL.md). [house]
- **Protocols.** List each `Protocol` with the behaviours it covers for unrelated types. Say where the design uses inheritance, and why it is a genuine is-a relationship that shares implementation. Why: a protocol needs no common base. Source: [domain design](../domain-design/SKILL.md). [bootstrap default]

### Errors

- **Exceptions.** List each new failure as an exception named `...Error`, defined in the module that raises it and rooted at the package's one base error. Say which built-in exceptions keep their standard meaning, and where a lower exception is translated with `raise ... from`. Why: callers can catch the package as a whole or one failure. Source: [error handling](../error-handling/SKILL.md). [bootstrap default] [ecosystem]
- **Absence and failure.** Say which operations return `None` because absence is a normal outcome. Say that every other failure is raised. Why: a sentinel return hides a failure from the caller. Source: [error handling](../error-handling/SKILL.md). [bootstrap default]
- **Reporting.** Say where the entry point catches the base error to print one message and exit non-zero. Why: anything else propagates with its traceback. Source: [error handling](../error-handling/SKILL.md). [bootstrap default]

### Dependencies

- **Packages compared.** For each general-purpose need (a parser, an encoder, retry, a conversion and the like), list the packages surveyed on PyPI with their latest release, recent commits and how widely they are depended on, then the one chosen and why. Write `no package found` when the survey finds none. Say how an untyped package is kept behind a typed boundary, and say whether an unreleased one is pinned to a full commit. Why: a package is tested by everyone who uses it, and the design records the comparison so review can check it. Source: [dependency selection](../dependency-selection/SKILL.md); [TJ Agents `work:design`](https://github.com/tj-agents/work/blob/4a05cc53dd081d25c48f3e787b899f2979da65c4/.agents/work/utility/design/SKILL.md) (decisions list the options considered). [house]

### Tests and toolchain

- **Tests.** List the acceptance cases as things to observe, and for each the test that proves it, named for the behaviour, in `tests/` mirroring the module it covers. Say which cases need a real object or a small in-memory fake, and what time or randomness is passed in. Why: the design's tests are what the build is checked against, and a test that reads the clock or the network is not deterministic. Source: [testing](../testing/SKILL.md); [TJ Agents `work:design`](https://github.com/tj-agents/work/blob/4a05cc53dd081d25c48f3e787b899f2979da65c4/.agents/work/utility/design/SKILL.md). [ecosystem] [bootstrap default]
- **Toolchain.** Say whether the change touches the Python version, the dependencies in `pyproject.toml`, or the verification gate. Why: a toolchain change affects every contributor. Source: [toolchain](../toolchain/SKILL.md). [bootstrap default] [ecosystem]

An example design records its answers like this. The names and the comparison are made up.

```text
Modules:   acme_cli.paths.search (finds an executable), acme_cli.paths (public: prepend), entry point acme_cli.main.
Types:     PageCount frozen dataclass, positive in __post_init__; Host enum with its executable and home on the member.
Dispatch:  PLUGINS: Mapping[Host, Plugins] chosen once in main; claude.plugins and codex.plugins each define refresh.
Errors:    AcmeCliError base; SearchError raised in paths.search, translated from OSError with "from".
Packages:  tenacity vs backoff: tenacity, more dependents and a release this year. No parser found for the format: written here.
Tests:     searching an empty PATH returns nothing (tests/paths/test_search.py); the clock is passed in.
```

## Check

For a Python design, check that each decision above is answered or marked not applicable, and that each answer follows the convention linked beside it.
