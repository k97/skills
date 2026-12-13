# Agent capability contract

This skill needs six things from its host. Claude Code is the reference implementation — the fullest column, not a special case. Where an agent provides less, degrade explicitly and say so in the report. Never assume a capability and fail silently.

## The matrix

| Capability | Claude Code | `AGENTS.md` agents (Codex, Cursor, others) | Gemini CLI | GitHub Copilot |
| --- | --- | --- | --- | --- |
| Auto-loaded memory file | `CLAUDE.md`. Also reads `AGENTS.md`, but by default only when there is no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` in the working directory or above (v2.1.277+) | `AGENTS.md`; in monorepos the nearest one to the edited file wins | `GEMINI.md`; also reads `AGENTS.md` when `context.fileName` in `settings.json` lists it, but `GEMINI.md` wins if both exist | `.github/copilot-instructions.md`; also reads `AGENTS.md`, at lower priority |
| Rules location, and when it loads | `.claude/rules/*.md`. Without `paths:` frontmatter a rule loads at launch, like CLAUDE.md; with `paths:` it loads only when matching files are touched. `@file` imports load with the file that imports them | Files linked from `AGENTS.md` are **not** loaded; the agent reads one only if it decides to. Cursor also has `.cursor/rules/*.mdc` (`alwaysApply: true`, or `globs:` to scope) | Files imported into `GEMINI.md` with `@file.md` load with it, always | `.github/instructions/*.instructions.md` — **each needs `applyTo:` frontmatter with a glob, or it is ignored**; `applyTo: "**"` applies always |
| Fresh reviewer | subagent dispatch, or `claude -p` | subagent or task dispatch where available; `codex exec` | `gemini -p` | generally none |
| Invocation | `/stage-gate --plan` | prose, or the host's own skill syntax | prose | prose |
| Init command | `/init` | varies | varies | none |
| Argument passing | flags in the invocation (`$ARGUMENTS`) | positional or prose | prose | prose |

`AGENTS.md` is the broadly adopted cross-tool format, not a two-or-three-tool niche. Treat it as the default for any agent not otherwise named here.

Rows 1 and 2 are what Gate 3 writes to. Row 3 is what Gates 1 and 2 need — see [reviewer-separation.md](reviewer-separation.md). Rows 4–6 are how a human reaches the skill at all.

**What row 2 means for Gate 3.** Splitting a rule out of the memory file only helps when the rule then loads less often. In Claude Code that means `paths:` scoping; an unscoped rules file costs the same as leaving the text in CLAUDE.md. Where linked files aren't loaded at all, a must-follow rule moved out of the memory file stops being followed, so it stays.

**Copilot's rules location has a trap.** A file written to `.github/instructions/` without `applyTo:` frontmatter is silently ignored — no error, no effect. When Gate 3 splits rules out there, every file it creates must carry a glob, e.g. `applyTo: "**"` for a rule that always applies.

## Detect, do not assume

The table names the agents this skill has been written against. It is not a closed set, and it is not an allowlist. For any agent not listed — and whenever the table and reality disagree — **detection wins**:

- **Memory file.** Use whichever of the four exists in the repo. Only one? Use it. Then check for these, before editing anything:
  - **A symlink** (`CLAUDE.md → AGENTS.md`): edit the target, never the link, and count the target's lines.
  - **A `CLAUDE.md` that imports `AGENTS.md`** (`@AGENTS.md`, usually with little else): the text lives in `AGENTS.md`. Count both files, and put shared content, the `## Gates` block included, in `AGENTS.md`.
  - **Both `CLAUDE.md` and `AGENTS.md` as separate files**: they drift, and each can end up with its own `## Gates` block and `Gate commits:` answer. Claude Code by default reads only `CLAUDE.md` here, other agents only `AGENTS.md`. Ask the user once which file is canonical; propose the gate block and preference line in that file only, and say that the other file's agents won't see them unless it imports or links the canonical one.
  - **Several of the others** (`GEMINI.md`, Copilot instructions): prefer the running agent's native file, and never fork content into two diverging copies.
- **Rules location.** Wherever the memory file already links its split-out rules. If it links none yet: `.claude/rules/` (Claude Code), `.github/instructions/` (Copilot), `.cursor/rules/` (Cursor), a file next to `GEMINI.md` imported with `@` (Gemini). Other `AGENTS.md` agents load nothing linked, so must-follow rules and lessons go in `AGENTS.md` itself.
- **Fresh reviewer.** Attempt dispatch, then a fresh headless process, per [reviewer-separation.md](reviewer-separation.md). If neither works, take the author-run fallback there and label the report `author-run review, no independent reviewer`.
- **Invocation and arguments.** Never require flag syntax. Every gate must be reachable from plain language; the flags are a shortcut where the host supports them, not the interface.

An agent missing from the table should degrade, not break.

## Personal files

When the memory file is checked in, the `## Gates` block and guardrails reach the whole team. Offer a personal home instead:

- **Claude Code, in a repo that already has a `CLAUDE.md`:** `CLAUDE.local.md` at the project root; it loads alongside `CLAUDE.md`. If `git check-ignore -q CLAUDE.local.md` fails, the proposal also adds it to `.git/info/exclude` (personal, never committed), or it would be committed for the whole team. Not in a repo that relies on `AGENTS.md` alone: a `CLAUDE.local.md` there stops Claude Code reading `AGENTS.md` under the default setting.
- **Any host:** the user's global instructions file (`~/.claude/CLAUDE.md`, or the host's equivalent). It applies to every project, so word the block for that.

## Verified vs designed-for

Claude Code is the only column exercised end to end. Its row 1 and row 2 entries, the 200-line target used by Gate 3, and the `CLAUDE.local.md` caveat come from Claude Code's memory documentation (code.claude.com/docs/en/memory), read on 2026-12-13 against Claude Code 2.1.340.

The other columns were checked against each vendor's own documentation, which confirms the file names and locations. Documentation agreement is not a runtime test: read those columns as _designed-for_, not proven. Untested support is a claim, not a feature.

When a row turns out to be wrong, fix the row. Do not add a special case somewhere else — the whole point of this file is that there is one place to look.
