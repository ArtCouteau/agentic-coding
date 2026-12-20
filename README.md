# agentic-coding

My Claude Code setup for research software: skills, hooks and global
instructions, installed as symlinks into `~/.claude`.

## Origin

Most skills started as a cherry-pick from Matt Pocock's
[skills](https://github.com/mattpocock/skills) (MIT licence). I am adapting
them to my own work: scientific Python codes, where a design must be agreed
before it is built and correctness is checked against physics.

| Skill | Origin |
|---|---|
| `grilling` | [productivity/grilling](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) |
| `grill-with-docs` | [engineering/grill-with-docs](https://github.com/mattpocock/skills/tree/main/skills/engineering/grill-with-docs) |
| `domain-modeling` | [engineering/domain-modeling](https://github.com/mattpocock/skills/tree/main/skills/engineering/domain-modeling) |
| `to-spec` | [engineering/to-spec](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-spec) |
| `to-tickets` | [engineering/to-tickets](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-tickets) |
| `implement-spec` | [engineering/implement-spec](https://github.com/mattpocock/skills/tree/main/skills/engineering/implement-spec) |
| `tdd` | [engineering/tdd](https://github.com/mattpocock/skills/tree/main/skills/engineering/tdd) |
| `retrospective` | [engineering/retro](https://github.com/mattpocock/skills/tree/main/skills/engineering/retro) |
| `setup-skills` | [engineering/setup-matt-pocock-skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/setup-matt-pocock-skills) |
| `writing-for-agents` | [productivity/writing-for-agents](https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents) |
| `implement-ticket`, `bro` | mine |

## Workflow

1. `grilling` / `grill-with-docs`: the agent interviews me on a design until
   every decision is explicit, and updates the glossary, notation and ADRs.
2. `to-spec`: the agreed design becomes a specification in a GitHub issue.
3. `to-tickets`: the specification is split into sub-issues, each a single
   task with a self-contained goal and its blockers.
4. `implement-ticket` / `implement-spec`: each ticket is built test-first
   (`tdd`) on its own branch and reviewed in a pull request.
5. `retrospective`: after a session, proposals to improve the skills
   themselves.

## Hooks

- `guard-main.py`: blocks pushes to the main branch, force pushes, and
  deletion of unmerged branches. Its cases run with
  `python3 hooks/test_guard_main.py`.
- `check-public-post.py`: blocks commits and GitHub posts that match a list
  of private patterns, read from `hooks/private-patterns.txt` (gitignored;
  see `private-patterns.example.txt` for the format).

Both run as `PreToolUse` hooks on Bash, registered in `~/.claude/settings.json`.

## Install

    ./install.sh

The script symlinks the skills, hooks and `global/CLAUDE.md` into `~/.claude`.
