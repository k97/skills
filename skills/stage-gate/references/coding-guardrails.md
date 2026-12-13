# Coding guardrails

This is the text `--hygiene` proposes to add to a project (as a rules file, or a section in the memory file) when no equivalent is present. Copy everything below the line, attribution included. It is the preventive half of Gates 1 and 2: without it the same rules only show up at review time, after the mistakes are made.

---

# Coding guardrails

Always on, for every change in this project.

- **Think before coding.** State your assumptions. If the request reads two ways, name both and say which you took; if something is unclear, ask instead of guessing. Say so when a simpler approach exists.
- **Simplicity first.** Write the least code that solves the request. No features, options or abstractions nobody asked for, and no handling for cases that can't happen. If it could be a quarter of the length, shorten it.
- **Surgical changes.** Touch only what the request needs. Match the existing style; don't reformat, refactor or "improve" neighbouring code. Remove what your own change made unused; mention other dead code rather than deleting it. Every changed line should trace to the request.
- **Goal-driven execution.** Turn the task into checks you can run — a failing test that then passes, a command whose output proves it — and keep going until they pass. For multi-step work, write each step with its check.

These lean towards care over speed. For trivial changes — a typo, an obvious one-liner — use judgment.

Adapted from the Karpathy guidelines in [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (stated as MIT in that repo's README and skill frontmatter), via [stage-gate](https://github.com/k97/skills/tree/main/skills/stage-gate).
