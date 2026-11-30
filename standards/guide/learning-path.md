# Python learning path

Use the change you are working on to pick a topic. The suggested sequence builds from language basics to packaging and testing.

1. Start with built-in types, truthiness, mutability and identity. Trace what changes when two names refer to the same list.
2. Follow arguments through a function. Compare positional arguments, keywords, defaults, `*args` and `**kwargs`.
3. Model a value used by the project. Decide what belongs on a dataclass, an enum or a protocol. [Domain design](../../plugins/python/skills/conventions/domain-design/SKILL.md) · [Enums](../../plugins/python/skills/conventions/enums/SKILL.md) · [Dispatch](../../plugins/python/skills/conventions/dispatch/SKILL.md)
4. Follow a type annotation through a caller and the implementation. Use a mypy diagnostic to identify an assumption about the value. [Code style](../../plugins/python/skills/conventions/code-style/SKILL.md) · [Naming](../../plugins/python/skills/conventions/naming/SKILL.md)
5. Trace an exception and the cleanup performed by a context manager. [Error handling](../../plugins/python/skills/conventions/error-handling/SKILL.md)
6. Follow iteration through a comprehension or generator. Identify when the work runs and how many times each input can be consumed.
7. Trace a public import back to its installed package and distribution. Use an actual source tree to see where its imports, exports and entry points live. [Project layout](../../plugins/python/skills/conventions/project-layout/SKILL.md) · [Modules and exports](../../plugins/python/skills/conventions/modules-and-exports/SKILL.md) · [Imports](../../plugins/python/skills/conventions/imports/SKILL.md)
8. Locate the interpreter and environment used by the project. Identify which questions uv, Ruff, mypy, pytest and the debugger can answer. [Toolchain](../../plugins/python/skills/conventions/toolchain/SKILL.md)
9. Work through a test using parametrization, fixtures, `tmp_path` or `monkeypatch`. Describe the behavior it verifies. [Testing](../../plugins/python/skills/conventions/testing/SKILL.md)
10. Explore the standard-library modules used in the change. Common starting points include `pathlib`, `logging`, `json`, `datetime`, `subprocess` and `argparse`. [Dependency selection](../../plugins/python/skills/conventions/dependency-selection/SKILL.md)
11. When a project needs concurrency, compare threads, processes and `asyncio` against the work it performs.

For language semantics, use the Python tutorial and library reference. The typing specification and Packaging User Guide cover their respective domains in more depth. [Python tutorial](https://docs.python.org/3/tutorial/) · [Standard library](https://docs.python.org/3/library/) · [Typing specification](https://typing.python.org/en/latest/spec/) · [Python Packaging User Guide](https://packaging.python.org/)
