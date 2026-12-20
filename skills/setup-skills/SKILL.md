---
name: setup-skills
description: Configure a repo for the to-spec, to-tickets and implement skills: GitHub Issues with two labels, the domain glossary (GLOSSARY.md), the notation (NOTATION.md) and ADRs (docs/adr/). Run once per repo.
disable-model-invocation: true
---

# Setup Skills

Prepare a repo for `to-spec`, `to-tickets`, `implement-spec` and `implement-ticket`: issues live in GitHub Issues, and domain knowledge lives in `GLOSSARY.md`, `NOTATION.md` and `docs/adr/`.

Explore, show what you found, confirm, then write.

## 1. Explore (read-only)

- `git remote -v`: the GitHub `owner/repo`.
- `gh auth status` and `gh repo view --json nameWithOwner,hasIssuesEnabled`.
- `gh api repos/<owner>/<repo>/labels --jq '.[].name'`: do `ready-for-agent` and `ready-for-human` exist?
- `CLAUDE.md` at the repo root, and whether it has an `## Agent skills` section.
- `GLOSSARY.md`, `NOTATION.md` and `docs/adr/`.

Stop and tell the user what to do if there is no GitHub remote, `gh` is not logged in (`gh auth login`), or Issues are disabled. Never authenticate or change repo settings yourself.

## 2. Confirm

Show the user what was found, the two files below with values filled in, and which labels will be created. Let them edit before anything is written.

## 3. Write

1. Create the missing labels:
   - `gh api repos/<owner>/<repo>/labels -f name=ready-for-agent -f color=0e8a16 -f description="Ready for an agent to implement"`
   - `gh api repos/<owner>/<repo>/labels -f name=ready-for-human -f color=d93f0b -f description="Needs a human: decision, review or manual work"`
2. Write `docs/agents/issue-tracker.md`:

```markdown
# Issue tracker: GitHub

Issues live in GitHub Issues: `<owner>/<repo>`. Use the `gh` CLI; pass `--repo <owner>/<repo>` outside the clone.

## Commands

- Create: `gh issue create --title "..." --body-file <file> --label <label>`
- Read: `gh issue view <n> --comments`
- List: `gh issue list --state open --json number,title,labels`
- Comment: `gh issue comment <n> --body-file <file>`
- Close: comment first, then `gh issue close <n>`
- Label: `gh issue edit <n> --add-label <label>`
- Sub-issue: `gh api repos/<owner>/<repo>/issues/<parent>/sub_issues -F sub_issue_id=$(gh api repos/<owner>/<repo>/issues/<child> --jq .id)`

## Labels

Only two labels are used:

- `ready-for-agent`: fully specified; an agent can implement it without asking.
- `ready-for-human`: needs a person (a decision, a review, hardware or manual work).

## Specs and tickets

- A **spec** is one issue, labelled `ready-for-agent`.
- A **ticket** is one issue per vertical slice, created as a sub-issue of its spec, with `## What to build`, `## Acceptance criteria`, `## Workload` and `## Blocked by` sections.
- Publish tickets blockers first, so every `#<n>` reference exists.
- After publishing, report the issue numbers and URLs to the user.
```

3. Add or update the `## Agent skills` section of `CLAUDE.md` (create the file if needed):

```markdown
## Agent skills

- Issues: GitHub Issues (`<owner>/<repo>`), labels `ready-for-agent` and `ready-for-human`. See `docs/agents/issue-tracker.md`.
- Domain: glossary in `GLOSSARY.md`, notation in `NOTATION.md`, decisions in `docs/adr/` (one short paragraph per ADR). Read them before writing specs or tickets, use the glossary's terms exactly, follow the conventions of the notation, and ask before contradicting an ADR.
```

Do not create `GLOSSARY.md`, `NOTATION.md` or ADR files; `domain-modeling` creates them when there is something to record. Do not touch any other file.

## 4. Done

Tell the user which labels and files were created.
