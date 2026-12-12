---
name: testing
description: "Use when writing, changing or reviewing Python tests: test_*.py files, pytest fixtures, conftest.py, test layout or the pytest configuration."
---

# Python testing

Owns test layout, naming, fixtures, isolation and the pytest configuration.

- Run every test with pytest, as plain functions with bare `assert`.
- Put tests in the top-level `tests/`, outside the package, with no `__init__.py`, under `--import-mode=importlib`. Mirror the module's path: `src/pkg/parsing.py` is tested by `tests/test_parsing.py`. A script repository ([project layout](../project-layout/SKILL.md)) keeps its existing test directories.
- Name a test `test_<unit>_<behaviour>` for what it proves, such as `test_parse_rejects_empty_input`.
- Put shared setup in a fixture in the nearest `conftest.py`, function-scoped unless a wider scope is measurably needed. Use `tmp_path` for files and `monkeypatch` for environment and attributes.
- Test one behaviour over several inputs with one `@pytest.mark.parametrize` test, and an expected exception with `pytest.raises(XError, match=...)`.
- Keep tests deterministic and independent: offline, in any order, with time or randomness passed in.
- Use real objects and small in-memory fakes; patch with `unittest.mock` only an external boundary that cannot be passed in.
- Run pytest strict (`strict = true`), with warnings as errors and network access disabled by pytest-socket.
- Format, lint and type-check tests like production code; the [toolchain](../toolchain/SKILL.md) gate covers `tests/`.

## Check

Check that each test is named for a behaviour, mirrors its module, is deterministic and uses fakes before mocks.
