# Python enums

Owns how a closed set of choices is defined and handled. Choosing
behaviour per member belongs to [dispatch](dispatch.md).

## Baseline

- A closed set of choices is an `enum.Enum` (`StrEnum` when the value must be a string), never loose string
  constants. Code that handles every member ends in `assert_never`. Enforced by mypy `exhaustive-match`.
  Source: enum
  docs; typing docs, `assert_never`. [ecosystem]

## House

- Data that differs per member lives on the member, assigned in the enum's `__init__`, never in a parallel
  dict or an `if` on the member. Enforced for identifiable enum keys by `PY013`. [house]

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
