# Coding standards

What a script can check is checked by the hooks in `.pre-commit-config.yaml`. This file holds the rest: a **rule** states what the code does, and a **preference** says "prefer X, because Y" and yields to a better reason.

## Design

- Prefer composition for what an object does and inheritance for what it is, because behaviour spread over a hierarchy is hard to find.
- Prefer a single parent that is abstract, because a reader then has one place to look and a missing method fails at instantiation.
- Prefer explicit dependencies, passed through constructors, because a run is then described by the script that builds it.
- An interface is an abstract base class; an implementation marks its methods `@override`.
- A helper that does not need `self` is a private module function, placed below the classes that use it.

## Names

- Use the terms of `GLOSSARY.md` and the conventions of `NOTATION.md`.

## Tests

- A test compares with a closed form or a benchmark, checks a conservation law, a budget, an identity or a symmetry, measures an order of convergence, or checks reproducibility. Nothing else is tested.
- A tolerance has an origin: round-off, the truncation order or the sampling error.
- Extend an assertion before adding a test, and fold tests that check the same identity.
- Tiers follow cost: `fast` on every commit, `full` on every push, `validation` by hand on large grids.

## Docstrings

- One sentence on one line, stating what the name and the signature cannot; one that carries physics, such as a sign or a normalisation, keeps what it needs.
- Math is inline TeX between `$...$`, only where a formula settles a convention.

## Checks

- When a check seems to need a comment, a `# noqa` or a `# type: ignore`, stop and ask.
