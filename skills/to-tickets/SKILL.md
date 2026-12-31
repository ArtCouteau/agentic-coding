---
name: to-tickets
description: Break a plan, spec, or the current conversation into tracer-bullet tickets, each declaring its blockers, published as GitHub sub-issues of the spec.
disable-model-invocation: true
---

# To Tickets

Break a plan, spec, or conversation into a set of **tickets**: tracer-bullet vertical slices, each declaring the tickets that **block** it.

Issues live in GitHub (see the `## Agent skills` section of `CLAUDE.md` and `docs/agents/issue-tracker.md`). If they are missing, tell the user to run `/setup-skills`.

## Process

### 1. Gather context

Work from whatever is already in the conversation context. If the user passes a reference (a spec path, an issue number or URL) as an argument, fetch it and read its full body and comments.

### 2. Explore the codebase (optional)

If you have not already explored the codebase, do so to understand the current state of the code. Ticket titles and descriptions should use the project's domain glossary vocabulary, follow the conventions of its `NOTATION.md`, if any, and respect ADRs in the area you're touching.

Look for opportunities to prefactor the code to make the implementation easier. "Make the change easy, then make the easy change."

### 3. Draft vertical slices

Break the work into **tracer bullet** tickets.

<vertical-slice-rules>

- Each slice cuts a narrow but COMPLETE path from the equation to a checked result (the term, its place in the solver, its output, its check): vertical, NOT a horizontal slice of one layer
- A completed slice is verifiable on its own, by the rows of the spec's **Verification** table it carries. Every `fast` and `full` row belongs to exactly one ticket; `validation` rows stay in the spec, for the user to run
- Each slice is sized to fit in a single fresh context window
- Any prefactoring should be done first

</vertical-slice-rules>

Give each ticket its **blocking edges**: the other tickets that must complete before it can start. A ticket with no blockers can start immediately.

Give each ticket its **workload**: a size and the agent that builds it. They are independent: size is scope, agent is judgment.

- **Size**: how much of a fresh context window the ticket fills.
  - `S`: one module and its tests; the change is plain from the ticket.
  - `M`: a few modules across one seam; the implementer reads the neighbours first.
  - `L`: close to a full window. An `L` is a split candidate: split it, or say in the quiz why it holds together.
- **Agent**: the model whose judgment the ticket needs.
  - `haiku`: the ticket leaves no choices (a rename, a migrate batch).
  - `sonnet`: the default; a clear spec within established patterns.
  - `opus`: the ticket makes choices the spec leaves open, or touches subtle invariants (numerics, concurrency, a public API).
  - `human`: a `ready-for-human` ticket.

Give each ticket its **effect on results**, what it does to the outputs of the existing cases:

- `identical`: equal bit for bit. The default, and what every prefactoring declares.
- `round-off`: different only at the level of the floating-point precision, as when operations are reordered.
- `changed`: anything else. Say which cases, and why the physics or the numerics asks for it.

Keep a `changed` ticket small and apart from refactoring, so that a difference has one possible cause.

**Wide refactors are the exception to vertical slicing.** A **wide refactor** is one mechanical change (rename a field, retype a shared symbol) whose **blast radius** fans across the whole codebase, so a single edit breaks thousands of call sites at once and no vertical slice can land green. Don't force it into a tracer bullet; sequence it as **expand–contract**. First expand: add the new form beside the old so nothing breaks. Then migrate the call sites over in batches sized by blast radius (per package, per directory), each batch its own ticket blocked by the expand, keeping CI green batch to batch because the old form still exists. Finally contract: delete the old form once no caller remains, in a ticket blocked by every migrate batch. When even the batches can't stay green alone, keep the sequence but let them share an integration branch that all block a final integrate-and-verify ticket; green is promised only there.

### 4. Quiz the user

Present the proposed breakdown as a numbered list. For each ticket, show:

- **Title**: short descriptive name
- **Blocked by**: which other tickets (if any) must complete first
- **What it delivers**: what can be computed or trusted once it is done
- **Check**: the rows of the **Verification** table it carries, or "none"
- **Effect on results**: `identical`, `round-off` or `changed`
- **Workload**: size and agent, each with a one-clause reason

Ask the user:

- Does the granularity feel right? (too coarse / too fine)
- Are the blocking edges correct: does each ticket only depend on tickets that genuinely gate it?
- Should any tickets be merged or split further?
- Is each effect on results what you expect?
- Do the sizes and agents fit? Is every `L` justified?

Iterate until the user approves the breakdown.

### 5. Publish the tickets

Check each body against **Public writing** in `~/.claude/CLAUDE.md`. Publish one GitHub issue per approved ticket, blockers first, so every `#<n>` reference exists:

- create each ticket as a sub-issue of the spec when the source was a spec issue;
- label it `ready-for-agent` when an agent can do it alone, `ready-for-human` when it needs a person (a decision, a review or manual work);
- list its blockers in the `## Blocked by` section.

Work the **frontier**: any ticket whose blockers are all done. For a purely linear chain that means top to bottom.

Do NOT close or modify the spec issue, other than adding sub-issues.

<issue-template>

## What to build

What can be computed or trusted once this is done, with a pointer to the equations and the design of the spec.

## Check

The claim, the equation, the expected value, the tolerance with its origin, and the tier, from the spec's **Verification** table. Or "None: no physics", with what to check once by hand.

## Effect on results

`identical` | `round-off` | `changed`: which cases, and why

## Performance

Only when the ticket touches the time loop, the transforms or the memory: the case on which to report time per step and peak memory, before and after.

## Acceptance criteria

- [ ] Criterion 1
- [ ] Criterion 2

## Workload

- Size: `S` | `M` | `L`: one-clause reason
- Agent: `haiku` | `sonnet` | `opus` | `human`: one-clause reason

## Blocked by

- `#<n>` for each blocking ticket, or "None (can start immediately)".

</issue-template>

Avoid specific file paths or code snippets: they go stale fast. Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.
