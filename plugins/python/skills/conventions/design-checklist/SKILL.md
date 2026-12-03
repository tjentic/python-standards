---
name: design-checklist
description: Use when writing or reviewing the design of a Python change, to check that it decides the distribution, modules, types, protocols, exceptions, dependencies and tests before any code.
---

# Python design checklist

Owns what a design for Python code must decide.

`design:levels` says which work needs a design, and `design:approach` says what every design contains and how much of this list a design at each level answers. Answer each decision below in the design, never in the requirements, or say why it does not apply. Each answer follows the linked convention.

## Structure

- **Distribution.** Say whether the change lives in the existing distribution, a new one, or a workspace member. A new distribution or workspace needs a concrete reason, such as an independently consumed library or a separate deployable. [project layout](../project-layout/SKILL.md) · [modules and exports](../modules-and-exports/SKILL.md)
- **Modules.** List each new module and package with one sentence on what it owns, named for its responsibility and grouped below the owner-qualified import root. Say whether any module is a `utils`, `helpers`, `common` or `misc` bucket and rename it for its responsibility. [modules and exports](../modules-and-exports/SKILL.md)
- **Public API.** List the names each package exposes, as its `__all__` would; the rest take a leading underscore. [modules and exports](../modules-and-exports/SKILL.md)
- **Entry point and I/O.** Say where the program starts and what it reads from the process: arguments, environment, configuration, the clock. Say whether any other module reads them or does I/O on import. [project layout](../project-layout/SKILL.md) · [modules and exports](../modules-and-exports/SKILL.md)
- **Dependency direction.** Say which module depends on which, lower-level first, where a cycle could arise and which module owns the shared contract that removes it. [imports](../imports/SKILL.md)

## Types

- **Records and values.** For each record that crosses a function boundary, give the class (normally a dataclass), whether it is a frozen value or a mutable record with identity, and the invariant it carries and where it is checked. [domain design](../domain-design/SKILL.md)
- **Closed choices.** List each closed set of choices as an enum, with per-member data on the member. [enums](../enums/SKILL.md)
- **Dispatch.** Say where behaviour is chosen by a key or type: one module per member with the same function names, a `Protocol` that types them, and a table that selects the implementation once at the entry point. [dispatch](../dispatch/SKILL.md)
- **Behaviour owner.** For each operation, name the type that owns it when it depends on that type's data or invariants; a stateless operation on standard-library or third-party objects is a module-level function. [domain design](../domain-design/SKILL.md)
- **Open modelling choices.** Domain design records no convention for entities, aggregates, layers or persistence mapping. Where the change needs one, state the choice and its reason as a new decision, and propose it through `dev:adopting-conventions` when other projects need it. [domain design](../domain-design/SKILL.md)

## Boundaries

- **Adapters.** For each external system, name the module that owns the connection, lookups and serialisation, and the typed values and errors it exposes. Domain values pass to it directly. [domain design](../domain-design/SKILL.md) · [dependency selection](../dependency-selection/SKILL.md)
- **Protocols.** List each `Protocol` with the behaviours it covers for unrelated types. Say where the design uses inheritance and why it is a genuine is-a relationship that shares implementation. [domain design](../domain-design/SKILL.md)

## Errors

- **Exceptions.** List each new failure as an exception named `...Error`, defined in the module that raises it and rooted at the package's base error. Say which built-ins keep their standard meaning and where a lower exception is translated with `raise ... from`. [error handling](../error-handling/SKILL.md)
- **Absence and failure.** Say which operations return `None` because absence is normal; every other failure is raised. [error handling](../error-handling/SKILL.md)
- **Reporting.** Say where the entry point catches the base error to print one message and exit non-zero. [error handling](../error-handling/SKILL.md)

## Dependencies

- **Packages compared.** For each general-purpose need, list the packages surveyed on PyPI with latest release, recent commits and how widely depended on, then the one chosen and why; write `no package found` when the survey finds none. Say how an untyped package is kept behind a typed boundary and whether an unreleased one is pinned to a full commit. [dependency selection](../dependency-selection/SKILL.md)

## Tests and toolchain

- **Tests.** List the acceptance cases as things to observe and for each the test that proves it, named for the behaviour, in `tests/` mirroring the module. Say which cases need a real object or a small in-memory fake, and what time or randomness is passed in. [testing](../testing/SKILL.md)
- **Toolchain.** Say whether the change touches the Python version, the dependencies in `pyproject.toml`, or the verification gate. [toolchain](../toolchain/SKILL.md)

```text
Modules:   acme_cli.paths.search (finds an executable), acme_cli.paths (public: prepend), entry point acme_cli.main.
Types:     PageCount frozen dataclass, positive in __post_init__; Host enum with its executable and home on the member.
Dispatch:  PLUGINS: Mapping[Host, Plugins] chosen once in main; claude.plugins and codex.plugins each define refresh.
Errors:    AcmeCliError base; SearchError raised in paths.search, translated from OSError with "from".
Packages:  tenacity vs backoff: tenacity, more dependents and a release this year. No parser found for the format: written here.
Tests:     searching an empty PATH returns nothing (tests/paths/test_search.py); the clock is passed in.
```

## Check

Check that each decision is answered or marked not applicable, and that each answer follows its linked convention.
