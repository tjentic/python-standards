---
name: error-handling
description: Use when defining, raising, catching or propagating Python exceptions, or cleaning up after a failure.
---

# Python error handling

Owns exception types, raising, catching, propagation and cleanup.

- Catch the narrowest exception the handler can deal with (name the type), and handle every caught exception. `except Exception` appears only at an entry point or a boundary that reports and carries on.
- Translate an exception with `raise NewError(...) from error`, or rethrow with a bare `raise`.
- A `try` body holds only the statement that can raise; the success path goes in `else`.
- A package's own failures are exceptions named `...Error`, defined in the module that raises them and rooted at one `<Package>Error(Exception)` base.
- A built-in exception keeps its standard meaning (`ValueError` for a bad value, `TypeError`, `KeyError`, `NotImplementedError`).
- Failure is raised. A `None` return means only that absence is a normal outcome (`find`, `get`).
- `assert` states an invariant that holds unless the code is wrong; input validation uses exceptions.
- Cleanup is a `with` block or `try`/`finally`; `__del__` never does cleanup.
- An entry point catches the package's base error to print one message and exit non-zero; anything else propagates with its traceback.

```python
try:
    parse(value)
except ValueError as error:
    raise InputError("invalid input") from error
```

## Check

Check each handler's width, that translations use `from`, and that the entry point reports the base error.
