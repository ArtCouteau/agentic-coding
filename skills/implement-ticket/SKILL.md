---
name: implement-ticket
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it from GitHub (`gh issue view <n> --json title,body,labels,comments`) and state its title before starting. If the reference is ambiguous, ask. If it is labelled `ready-for-human`, stop and ask the user first.

## A ticket

Read the ticket's `## Workload` and `## Effect on results`. A ticket without a workload counts as `M`, `sonnet`; one without an effect counts as `identical`: tell the user.

1. Spawn one fresh **implementer subagent** in the foreground, with the ticket's agent as `model`, pointed at the ticket, its spec and `CODING_STANDARDS.md`. It calls the Skill tool with `verify`, commits its work to the current branch and returns the report that skill asks for. If the measured effect on results differs from the ticket's, stop and ask the user.
2. Call the Skill tool with `code-review` at the level the size names (`S` low, `M` medium, `L` high). When the ticket touches an equation or a scheme, or declares `changed`, also have a fresh **reviewer subagent** on `model: opus` call the Skill tool with `review-science`.
3. Fix the findings with a second fresh implementer subagent on the ticket's `model`, which commits to the current branch.
4. Have a fresh reviewer subagent on `model: opus` call the Skill tool with `review-style` on the fixed code. Fix the findings it marks to be fixed, with results `identical`, and give the user the splits and the preferences it leaves to them.
5. Run the hooks, the full test suite and the comparison of results once more after the last fix.
6. **Orphan report**, when `pyproject.toml` configures `[tool.vulture]`: run `.venv/bin/vulture` on the current branch and on its base, and report to the user each line the current branch adds, marked _orphaned_ (the work removed its last caller) or _uncalled_ (the work added it without a caller). Report only: whether an orphan stays is the user's call.

A ticket that belongs to a spec still being built skips step 4: the style review runs once, on the whole spec.

## Work without a ticket

Work described in the conversation has no workload: build it yourself. Read `CODING_STANDARDS.md`, agree with the user on the check and the effect on results, call the Skill tool with `verify`, then run steps 2 to 6, making the fixes yourself. Commit your work to the current branch.
