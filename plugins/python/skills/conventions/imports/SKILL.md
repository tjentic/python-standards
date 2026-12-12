---
name: imports
description: Use when adding, changing or reviewing a Python import, an __init__.py re-export or __all__, or a public API that callers import.
---

# Python imports

Owns how callers consume Python modules and packages.

[modules and exports](../modules-and-exports/SKILL.md) owns namespace and API design; [dependency selection](../dependency-selection/SKILL.md) owns choosing dependencies; [toolchain](../toolchain/SKILL.md) owns declarations and runtime delivery.

- Import absolutely and package-qualified, at the top of the module, grouped into standard library, third-party and first-party and sorted by ruff `I`; import names explicitly.
- Import from the package's public API: `import package.module` when callers benefit from its namespace, or `from package import public_name`. Alias only to resolve a real name collision or follow an established library convention.
- Point runtime dependencies towards lower-level responsibilities. Resolve a cycle by moving the shared contract or behaviour to its real owner and updating both callers; a runtime import moved into a function is still a cycle. Use `TYPE_CHECKING` with postponed annotations only for an annotation-only dependency.
- Run `python -m package.module` or an installed entry point when execution needs package context, and install the distribution rather than running a nested source file.
- Consume another repository's code as an installed dependency. Diagnose a missing import in the interpreter that runs the entry point, checking the declared distribution, resolved dependency and delivered package, and fix it in the declaration or delivery, never through a sibling checkout, `sys.path`, `PYTHONPATH` or `spec_from_file_location`. A documented host adapter may establish its shipped bundle's package root.

## Check

Check which distribution owns the imported module and which installed names its callers consume. [Modules and exports](../modules-and-exports/SKILL.md)
