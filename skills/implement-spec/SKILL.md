---
name: implement-spec
description: "Implement the result of /to-spec and /to-tickets in code."
disable-model-invocation: true
---

You have been provided a spec. This spec should have tickets associated with it, describing how to implement the spec.

Issues live in GitHub (see the `## Agent skills` section of `CLAUDE.md` and `docs/agents/issue-tracker.md`). If they are missing, tell the user to run `/setup-skills`.

The goal is the entire spec implemented on a single **integration branch**, with every ticket resolved the way the issue tracker closes work.

The tickets are not a list of steps. They are a **task graph** with blocking relationships between them. This means there is always a **frontier** of tickets which are ready to be grabbed. Only `ready-for-agent` tickets are grabbed; a `ready-for-human` ticket on the frontier goes to the user.

Start every subagent with a fresh context window. Every prompt to one that writes code carries these **standing constraints**:

- Delete by literal path; put temporary files in a new folder of the scratchpad. The stash is shared between worktrees: commit instead.
- Pushing and posting on GitHub stay with you, the orchestrator.
- When a hook or a permission refuses an action, report it, with the command.
- `Co-Authored-By` names the model that wrote the commit.

Communication to and from subagents should be sparse. Communicate primarily through **context pointers**: to the spec, tickets, research notes, `CODING_STANDARDS.md`, and previous commits. Don't duplicate information already available via pointers.

**Implementer subagents** should be run in the background where possible for maximum concurrency.

## Build

1. Read the spec and tickets to understand the task graph, and each ticket's `## Workload` (size and agent) and `## Effect on results`. A ticket without a workload counts as `M`, `sonnet`; one without an effect counts as `identical`. Tell the user which tickets those were.

2. Use an **exploration subagent** (required when the graph holds an `L` ticket, pointed at those tickets; optional otherwise) to conduct any exploration required by the tickets - relevant codebase files or external documentation. Ensure the exploration subagent can save files - it should save its markdown notes in a directory outside the repo, accessible by all future subagents. This lets **implementer subagents** focus on implementation rather than exploration.

3. Create the integration branch. If the issue tracker closes work through PRs, or the user asks for one, open a draft PR after the first merge in step 5 (a branch with no commits ahead of main can't open one), marked as closing the spec and tickets. Check its body, and every later update of it, against **Public writing** in `~/.claude/CLAUDE.md`.

4. Use a fresh **implementer subagent** for each ticket, each in its own worktree on its own branch, spawned with the ticket's agent as `model`. Point `L` implementers at the exploration notes. Each implementer subagent:
   - confirms its worktree is based on the integration branch before starting, and resets onto it if not;
   - reads `CODING_STANDARDS.md` before writing code;
   - calls the Skill tool with `verify` to build the ticket, and returns the report that skill asks for;
   - merges the integration branch tip into its own branch before reporting done.

   A question the ticket leaves open comes back to you, and from you to the user, one decision per question.

5. Once an **implementer subagent** completes, compare its measured effect on results with the ticket's. If they differ, stop that branch and ask the user. Otherwise merge its work to the integration branch with a **merger subagent** on `model: sonnet`: conflicts need judgment.

6. When a merged ticket declares `changed`, have a fresh **reviewer subagent** on `model: opus` call the Skill tool with `review-science` on that ticket's diff, and fix its findings before starting any ticket it blocks.

7. If this changes the **frontier** of available tickets, kick off more **implementer subagents** to work on the new tickets. This allows for maximum concurrency.

## Review

Once all tickets are complete, on the integration branch:

8. **Scripts**: run the repo's hooks and full test suite. Everything passes before an agent reviews.

9. **Bugs and science**, at the same time:
   - call the Skill tool with `code-review`, at the level of the largest size on the graph (`S` low, `M` medium, `L` high);
   - have a fresh reviewer subagent on `model: opus` call the Skill tool with `review-science` on the whole branch, given the implementers' reports.

   Fix the findings of both in a single fresh implementer subagent, on the strongest agent any ticket named.

10. **Style**, on the fixed code: have a fresh reviewer subagent on `model: opus` call the Skill tool with `review-style`. A fresh implementer subagent fixes the findings that skill marks to be fixed, with results `identical`. The splits, and the preferences it leaves to the user, go in your final report.

11. Run the hooks, the full test suite and the comparison of results once more after the last fix.

12. **Orphan report**, when `pyproject.toml` configures `[tool.vulture]`: run `.venv/bin/vulture` on the integration branch and on its base, and report to the user each line the integration branch adds, marked _orphaned_ (the work removed its last caller) or _uncalled_ (the work added it without a caller). Report only: whether an orphan stays is the user's call.

## Finish

13. If a draft PR exists, complete its body: the effect on results, the checks added with their measured errors, and every `Tolerance:` and `Benchmark:` line with the reviewer's verdict. Then mark it ready for review. Otherwise, resolve each ticket the way the issue tracker closes work, and report the integration branch.

14. Report to the user what waits for them: the `validation` rows of the spec's **Verification** table to run by hand, the splits to settle, the orphans.

15. Clean up all **implementer subagent** worktrees.
