---
name: stage-gate
description: >-
  Use when a written plan is about to be built and its assumptions, ambiguities or success criteria need checking; when a finished diff needs checking for overcomplication or changes beyond the request; or after a merge, when the user asks to capture the cycle's lessons as rules. Triggers: "review my plan", "check the plan before we build", "any assumptions I missed", "gate this diff", "is this overcomplicated", "did I touch more than I needed", "capture lessons", "stage-gate".
license: MIT
metadata:
  version: "0.4.0"
  source: https://github.com/k97/skills/tree/main/skills/stage-gate
---

# Quality gates for a feature cycle

Reviews your work at the three points where problems are cheapest to catch: the plan before code is written, the diff before it is merged, and the repo after the merge. The plan and diff gates are run by a reviewer other than the author wherever the host allows it, and say so when it doesn't. The hygiene gate, which runs only when you ask, turns what was learned into rules and keeps CLAUDE.md or AGENTS.md short, showing every change as a diff for your approval first. Reviews are saved under `docs/reviews/`, and a one-line project preference (`Gate commits:`) decides whether each gate commits the files it wrote.

| Gate | Run it when | It checks | Writes |
| --- | --- | --- | --- |
| `--plan` | a plan exists, no code written yet | assumptions, ambiguity, simpler paths, runnable success criteria | its report |
| `--dev` | code is written, not yet merged | every hunk traces to the request | its report |
| `--hygiene` | the branch is merged, and the user asks | lessons captured, memory file lean and armed | memory file and rules, after the user approves the diff |

`--release` is the old name for `--hygiene`. It is honoured only when typed explicitly, and never inferred.

Run `--plan` and `--dev` at their boundary **even when the work looks finished**. That is the moment the gate is for, and the moment it is easiest to skip. The exception is trivial work: a plan of one obvious step, or a diff of a few lines with no behaviour change (typo, comment, version bump). Skip it, say so in one line, and run the gate when in doubt.

## Picking a gate

An explicit flag wins. With no flag, infer conservatively and say which gate you picked and why before running it:

- changes against the base branch (commits ahead of it, uncommitted edits, or untracked files) → `--dev`
- no such changes, and a plan pasted or written in this conversation, or a plan file the user named → `--plan`
- anything else → ask which gate. Never infer `--hygiene`: it edits the memory file, so it runs only when the user asks for it. A pre-0.4 `## Gates` block that says `merged → --release` is a cue to offer it, not to run it.

Changes confined to `docs/reviews/` (the gates' own reports) or to plan files (the plan folders in [references/plan-gate.md](references/plan-gate.md), or a plan file this conversation wrote) don't count as changes.

`--dev` takes `--base <branch>` to name the branch it diffs against; [references/diff-review.md](references/diff-review.md) says how the base is found without it.

Gates may be requested together when the user explicitly asks for two, such as `--dev` and then, once the branch is merged, `--hygiene`. Run them in cycle order, each with its own artifact, reviewer and verdict; never merge the reports, and let a blocking `--dev` stop the sequence. There is no `--full`: `--plan` never co-occurs with the others, since by the time there is a diff it has passed or been skipped.

Reference paths below resolve against this skill's own directory; the working directory is the user's project.

## Gate 1 — plan review (`--plan`)

**After planning, before any code.** Read [references/plan-gate.md](references/plan-gate.md) — it says which plan to gate (a plan in the conversation is the artifact; a file only when one is named) and the checks to run. Hand it to a reviewer per [references/reviewer-separation.md](references/reviewer-separation.md).

Verdict is **Ready to build** or **Needs answers**, blocking questions listed. Do not start implementing — the gate ends when the verdict is delivered.

## Gate 2 — diff review (`--dev`)

**After coding, before merge.** Read [references/diff-review.md](references/diff-review.md) — it carries the procedure for establishing the diff, the three lenses (Simplicity, Surgical, Verification), and the report format. Hand it to a reviewer per [references/reviewer-separation.md](references/reviewer-separation.md); an author reviewing their own diff has every justification still loaded.

Verdict is **Ship** or **Trim first**. This gate reports and saves its report; fixing the diff is a separate request.

## Gate 3 — hygiene pass (`--hygiene`)

**After merge, when asked.** The only gate that edits the project beyond its own reports. Read [references/memory-hygiene.md](references/memory-hygiene.md), which resolves the repo's memory file and rules location from [references/agents.md](references/agents.md). Two jobs, in order:

1. **Capture lessons** from this cycle's `--dev` reports and commits as rules.
2. **Keep the memory file lean and armed** — line-count triage, plus a `## Verification` section, the coding guardrails ([references/coding-guardrails.md](references/coding-guardrails.md)), and the gate-trigger block.

Every change is proposed as one diff and written only after the user approves it. The reference carries the thresholds, the fast no-op check that makes this affordable every cycle, and the day-zero bootstrap for a repo with no memory file yet.

## Saving and committing

Before any gate writes, read [references/gate-output.md](references/gate-output.md). It covers where reports are saved, the `Gate commits:` preference, what happens outside a git repo, and whether and how to commit.

## Sources

[references/sources.md](references/sources.md) — provenance, attribution, and why these gates do not replace always-on rules.
