# Gate 3 — hygiene pass (`--hygiene`)

Runs after a merge, and only when the user asks for it (SKILL.md, "Picking a gate"). Two jobs in order: capture what the cycle taught, then keep the agent memory file short enough that what it says still gets followed.

This is the only gate that edits the project beyond its own reports, so it **proposes before it writes**: every change goes into one diff, and nothing is written until the user approves it. It saves no report file; whether the approved edits are committed is decided by [gate-output.md](gate-output.md).

## Before anything

1. **Find the memory file** and its rules location with the matrix and detection rules in [agents.md](agents.md), including the case where both `CLAUDE.md` and `AGENTS.md` exist. "CLAUDE.md" elsewhere in this skill means "the memory file" in the general case.
2. **Refuse a dirty file.** Run `git status --porcelain --untracked-files=all -- <memory file> <rules location>`. If any file this gate would edit has uncommitted changes, stop: name the file and ask the user to commit or stash first. Editing it would mix the gate's changes into theirs. Outside a git repo this can't be checked; say so in the proposal.
3. **Notice a shared file.** If `git ls-files --error-unmatch -- <memory file>` succeeds, the file is checked in and the whole team gets what is added to it. The proposal then offers a personal home for the `## Gates` block and the guardrails as well ([agents.md](agents.md), "Personal files"); the user picks.

## Fast no-op check

Run this first so the gate stays cheap enough for every cycle:

- the memory file is under 200 lines (counted as in Job 2),
- a `## Verification` section exists,
- the coding guardrails are present where the host loads them at startup (the memory file, the personal file the user chose, or a rules file only where row 2 of [agents.md](agents.md) says it loads),
- the current gate-trigger block is present in the memory file or the personal file (the pre-0.4 wording doesn't count; see below),
- a `Gate commits:` line is set, there or in the user's global instructions ([gate-output.md](gate-output.md)),
- nothing new to capture: no finding that recurs across the cycle's `--dev` reports, and no user correction in the cycle's commits or this conversation (Job 1).

All true → report "no action needed" with the line count, and stop.

**No memory file at all?** Not a no-op: propose a new one from the target shape below — the Verification commands you discovered, the guardrails, the gate block and the commit preference — and write it once approved. This makes `--hygiene` the day-zero bootstrap for a new repo. It is also worth running right after your agent's init command (row 5 of [agents.md](agents.md)): auto-generated memory files are full of what the deletion list catches.

## Job 1 — capture lessons

**The cycle** runs from the most recent of these to `HEAD`: the latest tag (`git describe --tags --abbrev=0`), or the last commit that touched the memory file (`git log -1 --format=%H -- <memory file>`). With neither, it is the whole history.

Read, in order of signal strength:

1. **Findings that recur across the cycle's `--dev` reports** — `docs/reviews/????-??-??-dev-*.md` dated within the cycle.
2. **Corrections the user made** — in this conversation ("no, we always…", "stop doing…"), and in the cycle's commits (`git log <start>..HEAD`): fix-ups, reverts, "actually" commits.
3. **Non-obvious discoveries** — gotchas, footguns, things that cost real time.

For each: distill a rule of 10 lines or fewer, placed where the host will load it (rules location per [agents.md](agents.md); on hosts that load nothing linked, the memory file itself) — the behaviour, one line of why, nothing else. Dedupe against existing rules; extend an existing file over creating a near-duplicate. Skip anything the agent can infer from the codebase, and anything that only mattered once.

If a lesson is about a tool or framework rather than this project, and would apply in two or more projects, suggest a global skill (`~/.claude/skills/`, `~/.agents/skills/`, or wherever the host keeps them) with a name and description instead of a project rule.

## Job 2 — memory file triage

**Count the lines that hold the text.** For a symlink, count the target. For a memory file that `@`-imports others (a `CLAUDE.md` that is just `@AGENTS.md`, say), count it plus every file it imports: imported files load with it, so they cost the same.

| Lines | Proposal |
| --- | --- |
| Under 200 | No restructure. Propose cutting only what the deletion list below catches. |
| 200 or more | Propose a split, per the steps below. |

Why 200: Claude Code's memory docs set "under 200 lines per CLAUDE.md file", because longer files cost more context and get followed less. No other vendor in [agents.md](agents.md) publishes a number; this skill uses the same one everywhere.

**Always, regardless of length:**

- A `## Verification` section with runnable commands. If it is missing, discover them (package.json scripts, Makefile, justfile) and propose it. An agent that can run the checks catches its own mistakes before the user does.
- The coding guardrails, always on: a section, or a rules file linked from the memory file, with the text from [coding-guardrails.md](coding-guardrails.md). Propose it, attribution included, when nothing equivalent is present. This is the preventive half of Gates 1 and 2.
- The gate-trigger block below, in the memory file itself or the personal file the user chose — not in a rules file on a host that doesn't load rules files on its own ([agents.md](agents.md), row 2). Without it the gates only run when someone remembers to ask, and the boundaries are exactly where nobody does.

### The gate-trigger block

This block, verbatim:

```markdown
## Gates

Run the `stage-gate` skill at each boundary unless the change is trivial, with a reviewer other than the author where possible: plan written → `--plan`, code written before merge → `--dev`. After a merge, offer `--hygiene`; run it only if the user says yes.
```

If the project installed this skill under a different name, use that name. The `Gate commits:` line goes below it ([gate-output.md](gate-output.md)); the block still counts as verbatim with that line present.

**Earlier wording.** Before 0.4.0 the block read "…plan written → `--plan`, code written before push → `--dev`, merged → `--release`." It fails the no-op check, so the gate always proposes replacing it with the text above: the old one starts the hygiene pass after every merge instead of offering it.

## Refactor steps (200 lines or more)

1. **Find contradictions.** List instructions that conflict; the user picks which one stays.
2. **Keep the root essentials** in the memory file: a one-line project description; the package manager if it isn't npm; commands the agent can't guess; the project's gotchas and footguns; links to rules files, one line each; `## Gates`; `## Verification`. On a host that doesn't load linked files on its own, every must-follow rule stays too.
3. **Move only what moving saves** — that depends on the host ([agents.md](agents.md), row 2):
   - Claude Code: rules that matter only for part of the codebase go to `.claude/rules/<topic>.md` with `paths:` frontmatter, so they load only when matching files are touched. A rules file without `paths:` loads at launch like CLAUDE.md, and an `@` import loads with the file that imports it; neither saves anything, so whole-project rules stay put or get cut.
   - Hosts that don't load linked files: only reference material that is fine to read on demand (architecture notes, workflow docs) moves out.
   - Hosts that always load their rules files (Gemini `@` imports, Copilot `applyTo: "**"`, Cursor `alwaysApply`): moving organises the text but doesn't shorten what loads.
4. **Flag for deletion**, with a one-line reason each: API docs (link to them instead), code samples (the source shows the pattern), type definitions (they live in the code), advice that applies to any project ("keep functions small"), and anything the agent can learn by reading the repo. Flagged, never deleted without approval.

### Target shape

```markdown
# <Project name>

<What it is, in one line.>

## Commands

- `<command>` — <what it does; only commands an agent wouldn't guess>

## Gotchas

- <Something that has bitten someone here, and what to do instead>

## Rules

- [<Topic>](<rules location>/<topic>.md) — <when it applies>

## Gates

<the gate-trigger block above, verbatim>

Gate commits: <auto or off, as the user answered>

## Verification

- `<test command>` — <what it checks>
- `<lint or typecheck command>` — <what it checks>
```

## Proposal and approval

Show one proposal with everything the gate wants to change:

- lessons: new or extended rule files, full text;
- moves: each block, from where to where;
- flagged deletions, with reasons;
- additions: Verification, guardrails, gate block, `Gate commits:` line — with the target file for each, and the personal-file alternative when the memory file is shared;
- the before and after line count;
- the branch the edits land on, and, under `Gate commits: auto`, that the commit lands there too — including when that is the default branch.

Ask: apply all, apply some (which), or none. Write only what was approved, then commit per [gate-output.md](gate-output.md). If the host can't ask (headless, scheduled, no question tool), return the proposal, write nothing, and say so.

## Output

Report: which memory file was targeted and how its lines were counted; what was proposed and what was approved; for the approved part, lessons captured (file + one-line summary each), what moved where, what was deleted and why, and whether the gate-trigger block was present, updated or added; anything still awaiting the user's call; and the `Commit:` line from [gate-output.md](gate-output.md). Then stop.
