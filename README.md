# agentic-coding

My Claude Code setup for research software: skills, hooks and global
instructions, installed as symlinks into `~/.claude`.

## Origin

Most skills started as a cherry-pick from Matt Pocock's
[skills](https://github.com/mattpocock/skills) (MIT licence). I am adapting
them to my own work: scientific Python codes, written by one person or a few,
where the priorities are, in order, validation and reproducibility, clarity,
then performance.

| Skill | Origin |
|---|---|
| `grilling` | [productivity/grilling](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) |
| `grill-with-docs` | [engineering/grill-with-docs](https://github.com/mattpocock/skills/tree/main/skills/engineering/grill-with-docs) |
| `domain-modeling` | [engineering/domain-modeling](https://github.com/mattpocock/skills/tree/main/skills/engineering/domain-modeling) |
| `to-spec` | [engineering/to-spec](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-spec) |
| `to-tickets` | [engineering/to-tickets](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-tickets) |
| `implement-spec` | [engineering/implement-spec](https://github.com/mattpocock/skills/tree/main/skills/engineering/implement-spec) |
| `verify` | replaces [engineering/tdd](https://github.com/mattpocock/skills/tree/main/skills/engineering/tdd) |
| `retrospective` | [engineering/retro](https://github.com/mattpocock/skills/tree/main/skills/engineering/retro) |
| `setup-skills` | [engineering/setup-matt-pocock-skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/setup-matt-pocock-skills) |
| `writing-for-agents` | [productivity/writing-for-agents](https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents) |
| `implement-ticket`, `review-science`, `review-style`, `prior-art-code`, `prior-art-literature`, `bro` | mine |

## Workflow

1. `grilling` / `grill-with-docs`: the agent interviews me on a design until
   every decision is explicit, and updates the glossary, notation and ADRs.
   When it runs in circles, `prior-art-code` and `prior-art-literature` look
   for how other codebases and papers solved the same problem.
2. `to-spec`: the agreed design becomes a specification in a GitHub issue:
   equations, design as code, and a table of physical checks with their
   tolerances.
3. `to-tickets`: the specification is split into sub-issues, each with its
   check, its blockers and its effect on existing results (`identical`,
   `round-off` or `changed`).
4. `implement-ticket` / `implement-spec`: an agent builds each ticket with
   `verify`: write the check, see it fail, implement, then break the physics
   on purpose to prove that the check catches it.
5. Review, in order: the repo's scripts; `code-review` (built into Claude
   Code) for bugs and `review-science` for the physics; then `review-style`
   for consistency. The result is a pull request.
6. `retrospective`: after a session, proposals to improve the skills
   themselves.

## Rules, preferences and scripts

The skills are the same in every repo; the rules belong to each repo. What a
script can check is a hook. A design choice is a preference with its reason in
`CODING_STANDARDS.md`, so that an agent can still argue for a better one.
`setup-skills` copies starter standards, hooks and checks into a new repo,
which then owns them.

## Hooks

- `check-public-post.py`: blocks commits and GitHub posts that match a list
  of private patterns, read from `hooks/private-patterns.txt` (gitignored;
  see `private-patterns.example.txt` for the format).

It runs as a `PreToolUse` hook on Bash, registered in `~/.claude/settings.json`.

A GitHub ruleset protects `main` where the plan allows one. Elsewhere,
`protect-main.sh` does, as a `pre-push` hook of git, which receives the exact
branches of a push. `git push --no-verify` skips it. Its cases run with
`python3 hooks/test_protect_main.py`.

## Install

    ./install.sh
    ./install.sh --protect-main <repo>

The second form only adds `protect-main.sh` to a repo. The first symlinks the skills, hooks and `global/CLAUDE.md` into `~/.claude`,
and removes the links of skills that no longer exist here.
