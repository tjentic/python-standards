---
name: enums
description: Use when defining, using or reviewing a Python Enum or Literal, or handling a closed set of choices and the data each member carries.
---

# Python enums

Owns how a closed set of choices is defined and handled.

[dispatch](../dispatch/SKILL.md) owns choosing behaviour per member.

- Make a closed set of choices an `enum.Enum`, or `StrEnum` when the value must be a string. End code that handles every member in `assert_never`.
- Convert at the boundary and keep the member inside the domain: parse with `EnumType(raw_value)`, write with `member.value`, and use `str(member)` where an API needs a plain string from a `StrEnum`.
- Put data that differs per member on the member, assigned in the enum's `__init__`.
- When an external service adds and changes records at runtime, make the stable vocabulary the enum (a model family, say) and let the provider supply the concrete versioned identifier when the application resolves the choice.

```python
class Host(Enum):
    CLAUDE = ("claude", "CLAUDE_CONFIG_DIR")
    CODEX = ("codex", "CODEX_HOME")

    def __init__(self, executable: str, home_variable: str) -> None:
        self.executable = executable
        self.home_variable = home_variable
```

## Check

Check that each closed set is an enum, per-member data sits on the member and every match ends in `assert_never`.
