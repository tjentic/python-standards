---
name: conventions
description: Use the project's selected conventions when implementing Python, configuring the toolchain, or interpreting a Python standards checker diagnostic.
---

# Apply the Python standards

Select the conventions relevant to the change under `standards/convention/` in this package. Respect the project's own scope and explicit exceptions.

- For an import or public API change, trace which distribution owns the module and which installed names its callers consume. [Imports](../../standards/convention/imports.md) · [Modules and exports](../../standards/convention/modules-and-exports.md)
- Before writing general-purpose code (a class, decorator, parser, conversion or algorithm another project would need unchanged), search PyPI and survey the candidates. In review, flag hand-written code that a maintained package provides. [Dependency selection](../../standards/convention/dependency-selection.md)
- For a layout, dependency or packaging change, check the consuming interpreter, build metadata and lockfile. [Project layout](../../standards/convention/project-layout.md) · [Dependency selection](../../standards/convention/dependency-selection.md) · [Toolchain](../../standards/convention/toolchain.md)
- For modeling or dispatch, identify where the invariant belongs and how callers select behavior. [Domain design](../../standards/convention/domain-design.md) · [Enums](../../standards/convention/enums.md) · [Dispatch](../../standards/convention/dispatch.md)
- For implementation and review, check types, failures and the tests that establish the intended behavior. When showing source in a review, quote the relevant lines. [Code style](../../standards/convention/code-style.md) · [Error handling](../../standards/convention/error-handling.md) · [Testing](../../standards/convention/testing.md) · [Code excerpts](../../standards/convention/code-excerpts.md)

When the checker is installed, run `check-python-standards --root .` in the project under review. Use its reported path and rule ID to inspect the code. Use the project's own Ruff, mypy and pytest commands for its other checks. [Checker usage](../../standards/tool/check-python-standards.md)

If the conventions leave a decision open, identify it as such. Proposals to change a shared rule follow the maintainer's adoption process. [Adopting conventions](../../standards/instruction/adopting-conventions.md)
