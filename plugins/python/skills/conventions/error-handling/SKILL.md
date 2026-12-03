---
name: error-handling
description: Use when defining, raising, catching or propagating Python exceptions, or cleaning up after a failure.
---

# Python error handling

Owns exception types, raising, catching, propagation and cleanup.

## Baseline

- Catch the narrowest exception the handler can actually deal with. No bare `except:`; `except Exception` only at
  an entry point or a boundary that reports and carries on. Enforced by ruff `E722`, `BLE`. Source: PEP 8.
  [ecosystem]
- Never swallow an exception silently. Translate it with `raise NewError(...) from error`, or rethrow with a bare
  `raise`. Enforced by ruff `B904`. Source: PEP 3134. [ecosystem]
- A `try` body holds only the statement that can raise; the success path goes in `else`. Source: PEP 8; Python tutorial,
  "Handling Exceptions". Enforced by Ruff `TRY300`. [ecosystem]
- A package's own failures are exceptions named `...Error`, defined in the module that raises them and rooted at
  one `<Package>Error(Exception)` base, so callers can catch the package as a whole or one failure. Enforced by `PY011`. Source:
  PEP 8, "Exception Names". [bootstrap default]
- A built-in exception keeps its standard meaning (`ValueError` for a bad value, `TypeError`, `KeyError`,
  `NotImplementedError`); a package does not re-raise one under its own name. Source: built-in exceptions docs.
  [ecosystem]
- Failure is raised, not returned as `None` or a sentinel. A `None` return means only that absence is a normal
  outcome (`find`, `get`). Source: *Effective Python*. [bootstrap default]
- `assert` states an invariant that holds unless the code is wrong; it never validates input, because `python -O`
  removes it. Source: language reference, "The assert statement". [ecosystem]
- Cleanup is a `with` block or `try`/`finally`, never `__del__`. Enforced by `PY012`. Source: PEP 343; data model docs. [ecosystem]
- An entry point catches the package's base error to print one message and exit non-zero; anything else
  propagates with its traceback. Source: follows [project structure](../project-layout/SKILL.md)'s entry-point rule. [bootstrap default]

```python
try:
    parse(value)
except ValueError as error:
    raise InputError("invalid input") from error
```

## Check

For each raise and handler, check that it catches the narrowest exception it can handle, translates with `from` or re-raises, keeps the `try` body to the statement that can raise, raises the package's own `...Error` types rooted at one base, and cleans up with `with` or `finally`.
