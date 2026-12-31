---
name: to-spec
description: "Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed."
disable-model-invocation: true
---

Turn the conversation and your knowledge of the codebase into a spec. The decisions are already made: synthesise them, without a new interview.

Issues live in GitHub (see the `## Agent skills` section of `CLAUDE.md` and `docs/agents/issue-tracker.md`). If they are missing, tell the user to run `/setup-skills`.

## Process

1. Explore the area of the code, if you haven't already. Read `GLOSSARY.md`, `NOTATION.md`, `CODING_STANDARDS.md` and the ADRs of the area; use their terms and conventions throughout.
2. Draft **Design** and **Verification** and show both to the user. A few well-chosen checks beat many: each row guards a claim that no other row guards. Wait for agreement.
3. Write the spec from the template, check it against **Public writing** in `~/.claude/CLAUDE.md` (its rule on research exposure above all), publish it as one GitHub issue labelled `ready-for-agent`, and report its number and URL.

Leave out a section that has nothing to say.

<spec-template>

## Problem

What cannot be computed, trusted or understood today, and why it matters.

## Solution

What will be possible once this is done.

## Equations and numerics

- The equations solved or the quantities computed, following `NOTATION.md`
- The discretisation: scheme, order, dealiasing, stability limit
- The sign, normalisation and index conventions a reader could get wrong
- The source of each: a DOI with the equation number, or the derivation itself

## Design

The new or changed classes and functions as code: names, parents, signatures, and one example of use. No bodies and no file paths. Give the reason for each choice that departs from a preference of `CODING_STANDARDS.md`.

A class that is not shown here is a question for the user, not a choice for the implementer.

## Verification

| Claim | Check | Reference | Tolerance and origin | Tier |
|---|---|---|---|---|
| Advection conserves energy | mean power of the term on a random velocity | 0 | 1e-12, round-off | fast |

- Checks are of the kinds the `verify` skill allows: closed form or benchmark, conservation or identity, order of convergence, reproducibility.
- Tiers follow cost: `fast` on every commit, `full` on every push, `validation` for the large grids the user runs by hand. Validation runs stay in this table and are never tickets.
- Name what is checked once by hand and not kept as a test.

## Effect on results

For the existing cases: `identical`, `round-off` or `changed`, with the reason and the cases concerned.

## Performance

Only when the work touches the time loop, the transforms or the memory: the case on which time per step and peak memory are reported.

## Decisions

Other decisions made in the conversation, each with its reason and the option it rejected.

## Out of scope

What this spec leaves aside.

</spec-template>
