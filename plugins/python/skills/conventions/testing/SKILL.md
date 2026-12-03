---
name: testing
description: Use when writing or reviewing Python tests, fixtures, test layout or the pytest configuration.
---

# Python testing

Owns test layout, naming, fixtures, isolation and the pytest configuration. It assumes no framework, database or external infrastructure.

## Baseline

- pytest runs every test. Tests are plain functions using bare `assert`, never `unittest.TestCase` classes.
  Enforced by Ruff `PT009`, `TID251`. Source: pytest docs. [ecosystem]
- Tests live in the top-level `tests/`, outside the package, with no `__init__.py`, under
  `--import-mode=importlib`. A test module mirrors the module it tests: `src/pkg/parsing.py` is tested by
  `tests/test_parsing.py`. Enforced by `PY014`. Source: pytest, "Good Integration Practices". [ecosystem]
- A test is named for the behaviour it proves: `test_<unit>_<behaviour>`, such as
  `test_parse_rejects_empty_input`. Source: pytest docs. [bootstrap default]
- Shared setup is a fixture in the nearest `conftest.py`, function-scoped unless a wider scope is measurably
  needed. Use the built-in `tmp_path` for files and `monkeypatch` for environment and attributes. Source: pytest
  fixtures docs. [ecosystem]
- One behaviour over several inputs is one `@pytest.mark.parametrize` test. An expected exception is
  `pytest.raises(XError, match=...)`. Enforced by Ruff `PT006`, `PT011`. Source: pytest docs. [ecosystem]
- Tests are deterministic and independent: no network, no reliance on order, and time or randomness passed in
  rather than read from the system. Enforced for direct clock reads by `PY017`; network isolation by pytest-socket.
  Source: pytest, "Good Integration Practices". [ecosystem]
- Prefer real objects and small in-memory fakes. `unittest.mock` patches only an external boundary that cannot
  be passed in. Source: unittest.mock docs, "Where to patch". [bootstrap default]
- pytest runs strict (`strict = true`: unknown markers, config keys and passing xfails fail) and turns warnings
  into errors. Source: pytest configuration docs. [bootstrap default]
- Test code is formatted, linted and type-checked like production code; [build and tooling](../toolchain/SKILL.md)'s gate covers `tests/`.
  [bootstrap default]

## House

- In a script repository ([project structure](../project-layout/SKILL.md)), tests stay in the test directories its layout already uses
  instead of a top-level `tests/`; every other testing rule applies. Tommy, 2026-10-18. [house]

```python
def test_parse_rejects_empty_input() -> None:
    with pytest.raises(ParseError, match="empty"):
        parse("")
```

## Check

For new or changed tests, check that they are plain pytest functions under `tests/` mirroring the module they test, named for the behaviour they prove, isolated with fixtures, `tmp_path` and `monkeypatch`, deterministic, and run strict with warnings as errors.
