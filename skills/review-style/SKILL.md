---
name: review-style
description: "Review a diff, or a whole repo, for consistency with its written standards and its existing patterns. Use last, on code whose bugs and science are already fixed."
---

Make the code read as if one person wrote it. Report findings; change nothing.

Run the repo's hooks first. What a script checks is settled there and is not a finding.

## Evidence

Every finding cites one of:

- a line of `CODING_STANDARDS.md`, or an ADR;
- an existing example in the repo, as `file:line`.

Your own taste is not evidence. For each new class, function or test, find its nearest existing neighbours and compare: where helpers live, inheritance or composition, how objects are built and passed, names, order within the file, docstrings.

Read changed documentation (standards, ADRs, README) as its reader would: each sentence is true of the code, and clear on first reading. A false or unclear sentence is a finding to be fixed, and needs no other evidence.

## Kinds of finding

- **Rule**: the code breaks a written rule, or departs from a pattern the repo follows everywhere else. To be fixed.
- **Preference**: the code departs from a "prefer X, because Y". Say what the departure gains and loses here. To be fixed, unless the spec's **Design** chose it or the implementer gave a reason; then the user decides.
- **Split**: the repo itself does the thing two ways. Show both as code, count the uses of each, recommend one, and let the user pick.

A pick on a split becomes a script when a script can check it, and otherwise a line of `CODING_STANDARDS.md` giving its reason. Propose which.

## Whole repo

Asked to survey a repo rather than a diff, look only for splits. Go through every module, group what you find by pattern, and rank the patterns by how often a reader meets them.

## Report

List the findings by kind: `file:line`, the evidence, the change you propose. Done means every new or changed definition of the diff, or every module of a survey, has been compared with its neighbours.
