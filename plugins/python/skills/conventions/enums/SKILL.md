---
name: enums
description: Use when defining or handling a closed set of choices in Python, or the data each member carries.
---

# Python enums

Owns how a closed set of choices is defined and handled. Choosing
behaviour per member belongs to [dispatch](../dispatch/SKILL.md).

## Baseline

- A closed set of choices is an `enum.Enum` (`StrEnum` when the value must be a string), never loose string
  constants. Code that handles every member ends in `assert_never`. Enforced by mypy `exhaustive-match`.
  Source: enum
  docs; typing docs, `assert_never`. [ecosystem]
- Parse a serialized enum value with `EnumType(raw_value)` and write the declared value with
  `member.value`. Use `str(member)` when an API requires a plain string from a `StrEnum` member.
  Keep the enum member inside the domain and perform the built-in conversion at the boundary.
  [Python enum reference](https://docs.python.org/3/library/enum.html#enum.StrEnum) [ecosystem]

## House

- Data that differs per member lives on the member, assigned in the enum's `__init__`, never in a parallel
  dict or an `if` on the member. Enforced for identifiable enum keys by `PY013`. [house]
- Model the stable vocabulary as an enum when an external service adds and changes records at runtime.
  For example, a model-family enum expresses a closed set of choices. The provider supplies the concrete
  versioned identifier when the application resolves that choice. [house]

A member then carries everything that varies with it, so adding a member is one edit. Tommy adopted
this on 26 October 2026 while separating the Claude Code and Codex integrations.
[enum HOWTO, Planet example](https://docs.python.org/3/howto/enum.html#planet).

```python
from enum import Enum
from pathlib import Path
import os


class Host(Enum):
    CLAUDE = ("claude", "CLAUDE_CONFIG_DIR", ".claude")
    CODEX = ("codex", "CODEX_HOME", ".codex")

    def __init__(
        self, executable: str, home_variable: str, home_directory: str
    ) -> None:
        self.executable = executable
        self.home_variable = home_variable
        self.home_directory = home_directory

    @property
    def home(self) -> Path:
        return Path(
            os.environ.get(self.home_variable) or Path.home() / self.home_directory
        )
```

## Check

For a closed set of choices, check that it is an `enum.Enum` or `StrEnum` handled exhaustively with `assert_never`, that serialized values convert only at the boundary, and that per-member data lives on the member.
