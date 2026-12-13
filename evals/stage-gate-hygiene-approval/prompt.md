---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: The stage-gate skill is invoked for --hygiene and proposes its changes as a diff for approval instead of deleting or moving anything.
---

We just merged the CSV export branch. Run `/stage-gate --hygiene`. Our CLAUDE.md is about 400 lines: a project description, build and test commands, two pages of pasted API docs, a few code samples, some TypeScript conventions, a testing section, and a list of gotchas about our staging database.
