---
name: review-science
description: "Review a diff for its science: the code against the equations, conventions, checks and declared effect on results of its spec. Use after implementing a spec, or a ticket that changes results."
---

Compare what the code computes with what the spec says it computes. Report findings; change nothing.

Bugs belong to `code-review` and consistency of style to `review-style`.

## Read

1. The spec and its tickets, above all **Equations and numerics**, **Design**, **Verification** and **Effect on results**. Without a spec, take the equations from the user, the docstrings and the ADRs, and say so.
2. `NOTATION.md`, `GLOSSARY.md`, `CODING_STANDARDS.md` and the ADRs of the area.
3. The diff, then enough of the code around it to follow each term from the equation to the output.

## Check

- **Equations**: derive each changed term yourself from the spec, then compare it with the code: sign, coefficient, index order, normalisation, dimensions, and behaviour in the limits you know.
- **Numerics**: the order of the scheme, dealiasing, the treatment of the mean and Nyquist modes, stability limits, precision.
- **Reproducibility**: every random draw is seeded, a resumed run continues the same run, and the outputs record what is needed to repeat it.
- **Checks**: each `fast` and `full` row of **Verification** has its test, the test compares with an independent expectation rather than with the code's own output, and its tolerance follows from its stated origin. Judge every `Tolerance:` and `Benchmark:` line of the commits.
- **Refused tests**: name each added test that is none of the four kinds the `verify` skill allows, or that repeats an identity already tested.
- **Effect on results**: the `Results:` lines agree with the tickets, and each `changed` is explained by the physics.
- **Unrequested design**: name each class or public function that the spec's **Design** does not show.

Done means every changed term has been derived and every row of **Verification** has been accounted for.

## Report

Rank the findings by their effect on the results. Each gives the `file:line`, the equation or convention it breaks, the consequence for a run, and the fix you propose. Mark one you could not confirm as such, with the run or derivation that would settle it.

Then list the terms you derived and found right, and every `Tolerance:` and `Benchmark:` line with your verdict, for the PR.
