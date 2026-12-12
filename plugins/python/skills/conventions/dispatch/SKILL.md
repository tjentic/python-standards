---
name: dispatch
description: Use when writing, changing or reviewing Python that picks behaviour by a key, enum member or type, such as an if/elif or match chain, a dict of handlers or a registry.
---

# Python dispatch

Owns how behaviour is chosen by a key.

[enums](../enums/SKILL.md) owns defining the key.

- Choose behaviour by a value's type with `functools.singledispatch` or `singledispatchmethod`.
- Put behaviour that differs per member of a closed key in one module or function per member, with identical function names, typed by a `Protocol`.
- Select the implementation once, at the entry point, from a dispatch table `Mapping[Key, Protocol]` holding the implementations themselves. Pass the selected implementation down; code below compares the key no further.

```python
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
