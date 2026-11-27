---
name: apply-python-standards
description: Apply the project's selected Python engineering conventions when implementing or reviewing Python changes, configuring its toolchain, or interpreting a house checker diagnostic.
---

# Apply the Python standards

Read the topics that cover the change. The labels in the guides distinguish Python practice, adopted baseline choices and Tommy's recorded house rules. Respect the target project's own scope and explicit exceptions.

- For a changed import or public API, trace which distribution owns it and what the installed caller imports. [Imports](../../standards/imports.md) · [Modules](../../standards/modules.md)
- For a package, project layout or dependency, inspect the consuming interpreter, metadata and lockfile. [Project structure](../../standards/structure.md) · [Build](../../standards/build.md) · [Libraries](../../standards/libraries.md)
- For a modelling decision, identify where the invariant or behavior belongs and how callers select it. [Domain design](../../standards/domain-design.md) · [Enums](../../standards/enums.md) · [Dispatch](../../standards/dispatch.md)
- For implementation and review, check typing, failure behavior and the tests that establish it. [Style](../../standards/style.md) · [Errors](../../standards/errors.md) · [Testing](../../standards/testing.md) · [Explaining Python](../../standards/explanation.md)

When the checker is available, run `check-python-standards --root .` from the target checkout and use each reported path and rule ID to inspect the source. Use the project's own Ruff, mypy and pytest commands for the rest of the checks. If the recorded standards leave a decision open, make that clear in the review.
