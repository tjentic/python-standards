---
name: design-checklist
description: Use when writing or reviewing the design of a Python change, to check that it decides the distribution, modules, types, protocols, exceptions, dependencies and tests before any code.
---

# Python design checklist

Owns what a design for Python code must decide.

`design:levels` and `design:approach` say which work needs a design and how much of this list it answers. Answer each decision in the design, not the requirements, following its linked convention, or say why it does not apply.

## Structure

- **Distribution.** The existing distribution, a new one or a workspace member; a new one needs a concrete reason, such as an independently consumed library or a separate deployable. [project layout](../project-layout/SKILL.md) · [modules and exports](../modules-and-exports/SKILL.md)
- **Modules.** Each new module and package and what it owns, named for that responsibility below the owner-qualified import root; rename any `utils`, `helpers`, `common` or `misc` bucket for its responsibility. [modules and exports](../modules-and-exports/SKILL.md)
- **Public API.** The names each package exposes, as its `__all__`; the rest take a leading underscore. [modules and exports](../modules-and-exports/SKILL.md)
- **Entry point and I/O.** Where the program starts, what process state it reads (arguments, environment, configuration, the clock), and whether any other module reads it or does I/O on import. [project layout](../project-layout/SKILL.md) · [modules and exports](../modules-and-exports/SKILL.md)
- **Dependency direction.** Which module depends on which, lower-level first, where a cycle could arise and which module owns the shared contract that removes it. [imports](../imports/SKILL.md)

## Types

- **Records and values.** For each record crossing a function boundary: its class (normally a dataclass), whether it is a frozen value or a mutable record with identity, and its invariant and where that is checked. [domain design](../domain-design/SKILL.md)
- **Closed choices.** Each closed set as an enum, with per-member data on the member. [enums](../enums/SKILL.md)
- **Dispatch.** Where behaviour is chosen by key or type: one module or function per member with the same names, a `Protocol` typing them, and a table that selects once at the entry point. [dispatch](../dispatch/SKILL.md)
- **Behaviour owner.** The type that owns each operation depending on its data or invariants; a stateless operation on standard-library or third-party objects, or one with no natural owner, is a module-level function. [domain design](../domain-design/SKILL.md)
- **Open modelling choices.** Entities, aggregates, layers and persistence mapping have no convention: state the choice and its reason as a new decision, and propose it through `dev:adopting-conventions` when other projects need it. [domain design](../domain-design/SKILL.md)

## Boundaries

- **Adapters.** For each external system, the module owning its connection, lookups and serialisation, and the typed values and errors it exposes; domain values pass to it directly. [domain design](../domain-design/SKILL.md) · [dependency selection](../dependency-selection/SKILL.md)
- **Protocols.** Each `Protocol` and the behaviours it covers for unrelated types; each use of inheritance and why it is a genuine is-a relationship sharing implementation. [domain design](../domain-design/SKILL.md)

## Errors

- **Exceptions.** Each new failure as a `...Error` defined in the module that raises it and rooted at the package's base error; which built-ins keep their standard meaning; where a lower exception is translated with `raise ... from`. [error handling](../error-handling/SKILL.md)
- **Absence and failure.** Which operations return `None` because absence is normal; every other failure raises. [error handling](../error-handling/SKILL.md)
- **Reporting.** Where the entry point catches the base error, prints one message and exits non-zero. [error handling](../error-handling/SKILL.md)

## Dependencies

- **Packages compared.** For each general-purpose need, the PyPI packages surveyed with latest release, recent commits and dependents, then the one chosen and why, or `no package found`. How an untyped package stays behind a typed boundary, and whether an unreleased one is pinned to a full commit. [dependency selection](../dependency-selection/SKILL.md)

## Tests and toolchain

- **Tests.** Each acceptance case as something to observe, with the test that proves it, named for the behaviour, in `tests/` mirroring the module; which cases need a real object or small in-memory fake; what time or randomness is passed in. [testing](../testing/SKILL.md)
- **Toolchain.** Whether the change touches the Python version, the `pyproject.toml` dependencies or the verification gate. [toolchain](../toolchain/SKILL.md)

```text
Types:    PageCount frozen dataclass, positive in __post_init__; Host enum with its executable on the member.
Dispatch: PLUGINS: Mapping[Host, Plugins] chosen once in main.
Errors:   AcmeCliError base; SearchError in paths.search, from OSError.
Packages: tenacity vs backoff: tenacity, more dependents and a release this year.
```

## Check

Check that each decision is answered, or marked not applicable, as its linked convention requires.
