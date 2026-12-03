---
name: testing
description: Use when writing or reviewing Python tests, fixtures, test layout or the pytest configuration.
---

# Python testing

Owns test layout, naming, fixtures, isolation and the pytest configuration.

- pytest runs every test. Tests are plain functions with bare `assert`.
- Tests live in the top-level `tests/`, outside the package, with no `__init__.py`, under `--import-mode=importlib`. A test module mirrors the module it tests: `src/pkg/parsing.py` is tested by `tests/test_parsing.py`. In a script repository ([project structure](../project-layout/SKILL.md)), tests stay in the test directories its layout already uses.
- A test is named `test_<unit>_<behaviour>` for what it proves, such as `test_parse_rejects_empty_input`.
- Shared setup is a fixture in the nearest `conftest.py`, function-scoped unless a wider scope is measurably needed. Use `tmp_path` for files and `monkeypatch` for environment and attributes.
- One behaviour over several inputs is one `@pytest.mark.parametrize` test. An expected exception is `pytest.raises(XError, match=...)`.
- Tests are deterministic and independent: offline, in any order, with time or randomness passed in.
- Prefer real objects and small in-memory fakes; `unittest.mock` patches only an external boundary that cannot be passed in.
- pytest runs strict (`strict = true`) and turns warnings into errors.
- Test code is formatted, linted and type-checked like production code; [build and tooling](../toolchain/SKILL.md)'s gate covers `tests/`.

```python
def test_parse_rejects_empty_input() -> None:
    with pytest.raises(ParseError, match="empty"):
        parse("")
```

## Check

Check that each test is named for a behaviour, mirrors its module, is deterministic and uses fakes before mocks.
