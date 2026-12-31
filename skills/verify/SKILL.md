---
name: verify
description: "Build a ticket against its physical check: write the check, watch it fail, implement, then break the physics to prove the check catches it."
---

Build the ticket so that a **check** against physics or a reference shows it is right.

Read first: the ticket, its spec's **Equations and numerics** and **Verification** sections, the repo's `CODING_STANDARDS.md`, and its `NOTATION.md`, if any.

## What earns a permanent test

A permanent test is one of four kinds:

1. a closed form or a benchmark;
2. a conservation law, a budget, an identity or a symmetry;
3. an order of convergence;
4. reproducibility: a resumed run equals the uninterrupted one, a seed gives one run, an offline pass equals the online one.

Anything else (plumbing, shapes, refused input, log text, edge cases) is checked once by hand, and the result goes in your report. The errors of the libraries are readable enough.

A test goes in the fastest tier it fits: tiers follow cost, not kind. Extend an assertion that already covers the identity before adding a test.

## Steps

1. **State the check** the ticket names: the equation, the expected value, and the **tolerance with its origin**, which is round-off, the truncation order or the sampling error. If the ticket makes a physical claim without a check, ask before inventing one. If it has no physics, add no test and go to step 3.
2. **Red**: write the check through the public interface. Run it and watch it fail because the physics is missing, not because of an import or a typo.
3. **Implement** until the check passes, running single test files as you go.
4. **Sabotage**: break the physics on purpose (flip a sign, change a coefficient, drop a term), run the check, and see it fail. Restore the code. A check that survives sabotage guards nothing: strengthen it and repeat. When the ticket builds a check that guards many things (a comparison of results, a hook), break each kind of input it claims to guard, starting with past bugs of that kind in the issues and the git log, and report what it misses.
5. **Clean up** names and duplication with every check passing.
6. **Prove the effect on results** the ticket declares, as below.
7. Run the type checker, the linters and the full test suite once.

Done means every acceptance criterion is covered by a check, an existing test or a hand check you report.

## Tolerances and benchmarks

The tolerance comes from the numerics, before the result is known. When a check misses it, look for the error in the code or in the derivation, and report the measured error if you cannot find it.

Loosening a tolerance, weakening or deleting a test, or regenerating a benchmark needs the user's agreement first. Once agreed, the commit message carries a line `Tolerance: <reason>` or `Benchmark: <reason>`. Published reference data never changes.

## Effect on results

Compare the outputs of the affected cases before and after the change, with the repo's comparison command. If it has none, run those cases at the base commit and at yours, on a small grid, for a few time steps, on CPU, and compare every output file. Keep the runs short: turbulence amplifies round-off until a harmless change looks like a real one.

- `identical`: every output is equal bit for bit.
- `round-off`: the differences stay at the level of the floating-point precision.
- `changed`: anything else.

The commit message carries a line `Results: identical`, `Results: round-off` or `Results: changed, <reason>`. If the measure differs from what the ticket declares, stop and report it: the ticket or the code is wrong, and the user decides which.

## Performance

When the ticket asks for it, measure time per step and peak memory before and after on the case it names. Report both; they are never a test.

## Report

- each check: the claim, the measured error, the tolerance and its origin;
- the sabotage you applied, and that the check caught it;
- the measured effect on results;
- hand checks and performance, if any;
- each class you added that the spec's **Design** does not show, and each preference of `CODING_STANDARDS.md` you departed from, with the reason.
