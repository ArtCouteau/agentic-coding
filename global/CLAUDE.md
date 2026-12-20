## Public writing

Issues, PRs, comments, commit messages and tracked docs are public. Write them from what a stranger with the repo can check.

- **Runs by case, not by machine**: describe a run by its case, mesh, precision and result ("512³ forced HIT, float64, on an 80 GB GPU: peak 73 GB"). Machine and GPU model names, cluster, paths, accounts and jobs stay in the conversation; library versions are public when the result depends on them.
- **Links resolve for any reader**: repo files, issues, public URLs. Material from a scratchpad or an artifact goes into the body itself, or stays out.
- **Research exposure**: when a public text would describe a method, derivation or result that is neither in the published literature nor already public in the repo, and you are unsure the user wants it public, ask before publishing.

A hook (`hooks/check-public-post.py` in the agentic-coding repo) blocks `gh` posts and commits that match private patterns; when it fires, rewrite the text, never the patterns.
