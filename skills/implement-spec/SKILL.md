---
name: implement-spec
description: "Implement the result of /to-spec and /to-tickets in code."
disable-model-invocation: true
---

You have been provided a spec. This spec should have tickets associated with it, describing how to implement the spec.

Issues live in GitHub (see the `## Agent skills` section of `CLAUDE.md` and `docs/agents/issue-tracker.md`). If they are missing, tell the user to run `/setup-skills`.

The goal is the entire spec implemented on a single **integration branch**, with every ticket resolved the way the issue tracker closes work.

The tickets are not a list of steps. They are a **task graph** with blocking relationships between them. This means there is always a **frontier** of tickets which are ready to be grabbed. Only `ready-for-agent` tickets are grabbed; a `ready-for-human` ticket on the frontier goes to the user.

Start every subagent with a fresh context window.

Communication to and from subagents should be sparse. Communicate primarily through **context pointers**: to the spec, tickets, research notes, and previous commits. Don't duplicate information already available via pointers.

**Implementer subagents** should be run in the background where possible for maximum concurrency.

## Steps

1. Read the spec and tickets to understand the task graph, and each ticket's `## Workload` (size and agent). A ticket without one counts as `M`, `sonnet`: tell the user which tickets those were.

2. Use an **exploration subagent** (required when the graph holds an `L` ticket, pointed at those tickets; optional otherwise) to conduct any exploration required by the tickets - relevant codebase files or external documentation. Ensure the exploration subagent can save files - it should save its markdown notes in a directory outside the repo, accessible by all future subagents. This lets **implementer subagents** focus on implementation rather than exploration.

3. Create the integration branch. If the issue tracker closes work through PRs, or the user asks for one, open a draft PR after the first merge in step 5 (a branch with no commits ahead of main can't open one), marked as closing the spec and tickets. Check its body, and every later update of it, against **Public writing** in `~/.claude/CLAUDE.md`.

4. Use a fresh **implementer subagent** for each ticket, each in its own worktree on its own branch, spawned with the ticket's agent as `model`. Point `L` implementers at the exploration notes. Each implementer subagent:
   - confirms its worktree is based on the integration branch before starting, and resets onto it if not;
   - calls the Skill tool with `tdd` to build the ticket;
   - merges the integration branch tip into its own branch before reporting done;
   - runs each git command as its own Bash call, since the worktree guard refuses chained git commands.

5. Once an **implementer subagent** completes, merge its work to the integration branch with a **merger subagent** on `model: sonnet`: conflicts need judgment.

6. If this changes the **frontier** of available tickets, kick off more **implementer subagents** to work on the new tickets. This allows for maximum concurrency.

7. Once all tickets are complete, call the Skill tool with `code-review` on the integration branch, at the level of the largest size on the graph (`S` low, `M` medium, `L` high). Fix all issues raised by the code review in a single fresh **implementer subagent**, on the strongest agent any ticket named.

8. **Orphan report**, when `pyproject.toml` configures `[tool.vulture]`: run `.venv/bin/vulture` on the integration branch and on its base, and report to the user each line the integration branch adds, marked _orphaned_ (the work removed its last caller) or _uncalled_ (the work added it without a caller). Report only: whether an orphan stays is the user's call.

9. If a draft PR exists, mark it ready for review. Otherwise, resolve each ticket the way the issue tracker closes work, and report the integration branch.

10. Clean up all **implementer subagent** worktrees.
