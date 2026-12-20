---
name: tdd
description: "Build a ticket test-first: red, green, refactor at the seams agreed in the spec."
---

Build the work test-first, one behaviour at a time.

1. Read the ticket's acceptance criteria and the spec's testing decisions. Test only at the seams the spec names; if none fits, ask before adding one.
2. **Red**: write one test for the next behaviour, through the public interface only. Run it and watch it fail for the right reason.
3. **Green**: write the least code that makes it pass. Run the test file.
4. **Refactor**: clean up names and duplication with all tests green. No behaviour change.
5. Repeat until every acceptance criterion is covered: by a passing test at an agreed seam, or by the existing suite where the repo's test rules give it no test of its own.
6. Run the type checker, the linters and the full test suite once at the end.

Rules:

- Assert external behaviour (values, errors, files written) within what the repo's test rules allow, never private helpers or internal calls.
- Keep each test small, deterministic and fast; mark slow or hardware-bound tests instead of skipping them silently.
- Follow the repo's conventions (`CLAUDE.md`), including its rules on docstrings and comments.
- Never weaken or delete a test to make it pass; if a test is wrong, say so and ask.
