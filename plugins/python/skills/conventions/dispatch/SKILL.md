---
name: dispatch
description: Use when Python code selects an implementation or behavior by a key, member or type.
---

# Python dispatch

Owns how behaviour is chosen by a key.

[enums](../enums/SKILL.md) owns defining the key.

- Behaviour chosen by the type of a value uses `functools.singledispatch` (or `singledispatchmethod`).
- Behaviour that differs per member of a closed key lives in one module (or function) per member with identical function names, typed by a `Protocol`.
- A dispatch table, `Mapping[Key, Protocol]`, selects the implementation once at the entry point. Code below it receives the selected implementation and compares the key no further; the table holds the implementations themselves.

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

Check that the key is compared once, at the entry point, and that every implementation matches the protocol.
