---
name: adopting-conventions
description: Use when proposing, adopting or changing a shared Python convention, or when a convention leaves a decision open or meets a project's own exceptions.
---

# Adopting conventions

Propose a shared convention when a recurring problem deserves the same answer across Python projects. Describe the problem using a concrete change, explain the alternatives, and identify the projects that would benefit. Keep framework-specific decisions with the projects or packages that use them.

The maintainer decides whether to adopt the proposal. Record an accepted rule in the convention skill that owns the subject. Include its reason, source and date. When a new house decision replaces an earlier default, update the earlier text so a reviewer can find the current rule.

The conventions preserve the origin of a rule with three labels.

| Label | Meaning |
| --- | --- |
| `ecosystem` | Established Python practice, supported by a cited source such as a PEP or the Python documentation. |
| `bootstrap default` | A choice the maintainer adopted among reasonable alternatives. The original baseline was adopted on 17 October 2026. |
| `house` | A maintainer decision grounded in project experience. |

Where a rule can be enforced reliably, update the relevant diagnostic and test it with a representative case. A change to what a new project should contain belongs in the generator's templates. [Python conventions](../) · [Checker](../../src/python_standards/checker.py) · [Project templates](../../src/python_standards/templates/)

## Check

Respect the project's own scope and explicit exceptions. If the conventions leave a decision open, identify it as such.
