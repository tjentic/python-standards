---
name: dispatch
description: Use when Python code selects an implementation or behavior by a key, member or type.
---

# Python dispatch

Owns how behaviour is chosen by a key. Defining the key itself
belongs to [enums](../enums/SKILL.md).

## Baseline

- Behaviour chosen by the type of a value uses `functools.singledispatch` (or `singledispatchmethod`), not an
  `isinstance` chain. Source: functools docs. [ecosystem]

## House

- Behaviour that differs per member of a closed key lives in one module (or function) per member with
  identical function names, typed by a `Protocol`. [house]
- A dispatch table, `Mapping[Key, Protocol]`, selects the implementation once at the entry point. Code below it
  receives the selected implementation and never compares the key again. Never wrap the implementations in a
  container object. [house]

One decision point means a fix to one variant cannot silently skip another, and mypy checks every
implementation against the protocol. Tommy adopted this on 26 October 2026 while separating the
Claude Code and Codex integrations. [PEP 544 protocols](https://peps.python.org/pep-0544/),
[functools.singledispatch](https://docs.python.org/3/library/functools.html#functools.singledispatch).

```python
from collections.abc import Mapping
from pathlib import Path
from typing import Protocol

import claude.plugins
import codex.plugins
from host import Host


class Plugins(Protocol):
    def refresh(self, project: Path) -> list[str]: ...


PLUGINS: Mapping[Host, Plugins] = {
    Host.CLAUDE: claude.plugins,
    Host.CODEX: codex.plugins,
}


def main(host: Host, project: Path) -> int:
    return len(PLUGINS[host].refresh(project))
```

## Check

For code that chooses behaviour by a key or type, check that type-based choice uses `functools.singledispatch`, that each member of a closed key has its own module or function behind one `Protocol`, and that one dispatch table selects the implementation once at the entry point.
