---
name: code-excerpts
description: Use when quoting Python source in a review, explanation or other written answer.
---

# Python code excerpts

Owns how Python is quoted in an explanation.

## Baseline

- Quote each file in its own top-level `python` block, never indented inside a list item, under a
  `path:line` line. Copy the code verbatim and replace imports, logging setup, argument parsing and
  other lines the point does not need with `...`.

Example:

`src/billing/invoice.py:42`

````python
...


def total(lines: Sequence[Line]) -> Decimal:
    return sum((line.amount for line in lines), start=Decimal(0))
````

## Check

When showing source in a review, quote the relevant lines.
