---
name: enums
description: Use when defining or handling a closed set of choices in Python, or the data each member carries.
---

# Python enums

Owns how a closed set of choices is defined and handled.

[dispatch](../dispatch/SKILL.md) owns choosing behaviour per member.

- A closed set of choices is an `enum.Enum` (`StrEnum` when the value must be a string). Code that handles every member ends in `assert_never`.
- Parse a serialized value with `EnumType(raw_value)` and write it with `member.value`; use `str(member)` when an API requires a plain string from a `StrEnum` member. The member stays inside the domain and the conversion happens at the boundary.
- Data that differs per member lives on the member, assigned in the enum's `__init__`.
- When an external service adds and changes records at runtime, model the stable vocabulary as an enum (a model-family enum, say) and let the provider supply the concrete versioned identifier when the application resolves the choice.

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

Check that each closed set is an enum, per-member data sits on the member and every match ends in `assert_never`.
