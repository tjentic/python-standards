---
name: error-handling
description: Use when writing or reviewing Python that raises, catches or defines an exception, or cleans up after a failure with try/finally or with.
---

# Python error handling

Owns exception types, raising, catching, propagation and cleanup.

- Catch the narrowest named exception the handler can deal with, and handle every one caught. Catch `Exception` only at an entry point or a boundary that reports and carries on.
- Translate with `raise NewError(...) from error`, or rethrow with a bare `raise`.
- Keep only the raising statement in a `try` body; put the success path in `else`.
- Name a package's own failures `...Error`, define each in the module that raises it, and root them at one `<Package>Error(Exception)` base.
- Use built-in exceptions for their standard meaning (`ValueError` for a bad value, `TypeError`, `KeyError`, `NotImplementedError`).
- Raise on failure. Return `None` only where absence is a normal outcome (`find`, `get`).
- Use `assert` for an invariant that holds unless the code is wrong, and exceptions for input validation.
- Clean up in a `with` block or `try`/`finally`, never `__del__`.
- In an entry point, catch the package's base error to print one message and exit non-zero; let anything else propagate with its traceback.

## Check

Check each handler's width, that translations use `from`, and that the entry point reports the base error.
