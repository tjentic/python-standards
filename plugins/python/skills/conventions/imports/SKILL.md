---
name: imports
description: Use when writing or changing a Python import, or a public API that callers import.
---

# Python imports

Owns how callers consume Python modules and packages.

[modules](../modules-and-exports/SKILL.md) owns namespace and API design; [libraries](../dependency-selection/SKILL.md) owns dependency selection; [build and tooling](../toolchain/SKILL.md) owns declarations and runtime delivery.

- Use absolute package-qualified imports at the top of the module, grouped into standard library, third-party and first-party and sorted by ruff `I`; import names explicitly.
- Import from the public API the package exposes: `import package.module` when callers benefit from that module's namespace, or `from package import public_name` for an explicit export. An alias resolves a real name collision or follows an established library convention.
- Runtime dependencies point towards lower-level responsibilities. Resolve a cycle by moving the shared contract or behaviour to its real owner and updating both callers. A runtime import moved into a function to hide a cycle is still a cycle; only an annotation-only dependency may use `TYPE_CHECKING` with postponed annotations.
- Run `python -m package.module` or an installed entry point when execution requires package context; running a nested source file directly does not substitute for installing its distribution.
- A cross-repository import consumes an installed dependency, following [libraries](../dependency-selection/SKILL.md) and [build and tooling](../toolchain/SKILL.md). Diagnose a missing import in the interpreter that runs the entry point: check the declared distribution, resolved dependency and delivered package. Fix it in the declaration or delivery, never by finding a sibling checkout, adding it to `sys.path`/`PYTHONPATH` or loading its source through `spec_from_file_location`. A documented host adapter can establish its shipped bundle's package root.

```python
# Consumer: distribution acme-cli is declared and installed by build and tooling.
from acme_cli.paths import prepend


def child_search_entries(entries: tuple[str, ...], tools: str) -> tuple[str, ...]:
    return prepend(entries, tools)
```

```text
Symptom: the deployed hook raises ModuleNotFoundError for acme_cli.
Check: identify the hook's actual Python interpreter and inspect its installed dependencies.
Repair: correct that launcher's dependency declaration or package delivery, then rerun the hook.
Verify: the hook succeeds with the producer checkout unavailable on Windows and Linux.
```

## Check

Check which distribution owns the imported module and which installed names its callers consume. [Modules and exports](../modules-and-exports/SKILL.md)
