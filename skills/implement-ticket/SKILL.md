---
name: implement-ticket
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it from GitHub (`gh issue view <n> --json title,body,labels,comments`) and state its title before starting. If the reference is ambiguous, ask. If it is labelled `ready-for-human`, stop and ask the user first.

## A ticket

Read the ticket's `## Workload`: its size and agent. A ticket without one counts as `M`, `sonnet`: tell the user.

1. Spawn one fresh **implementer subagent** in the foreground, with the ticket's agent as `model`, pointed at the ticket. It calls the Skill tool with `tdd` at the pre-agreed seams, runs typechecking and single test files regularly and the full test suite once at the end, and commits its work to the current branch.
2. Call the Skill tool with `code-review` at the level the size names (`S` low, `M` medium, `L` high).
3. Fix the findings with a second fresh implementer subagent on the same `model`, which commits to the current branch.
4. **Orphan report**, when `pyproject.toml` configures `[tool.vulture]`: run `.venv/bin/vulture` on the current branch and on its base, and report to the user each line the current branch adds, marked _orphaned_ (the work removed its last caller) or _uncalled_ (the work added it without a caller). Report only: whether an orphan stays is the user's call.

## Work without a ticket

Work described in the conversation has no workload: build it yourself.

Call the Skill tool with "tdd" where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, call the Skill tool with "code-review" to review the work.

Commit your work to the current branch.
