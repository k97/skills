# Changelog

Per-skill versions live in each `SKILL.md` under `metadata.version`. This file lists what changed and when.

## 2026-12-13

- **stage-gate 0.4.0** — review fixes; `--release` is renamed `--hygiene`. `--release` still works when typed, but neither name is ever inferred from git state.
  - **`--hygiene`** proposes every change as one diff and writes only what the user approves. It refuses to edit a memory or rules file with uncommitted changes, keeps project gotchas in the root file, and offers a personal file (`CLAUDE.local.md` or the user's global file) when the memory file is shared. Lessons come from the cycle's `docs/reviews/*-dev-*` reports and commits since the last tag or memory-file commit. The guardrails text now ships as `references/coding-guardrails.md`.
  - **Thresholds** follow Claude Code's docs: refactor above 200 lines (was 100). In Claude Code, rules move out only with `paths:` scoping, because unscoped `.claude/rules/` files load at launch. The agent matrix corrects which hosts auto-load linked rules, notes that Claude Code reads `AGENTS.md` when there is no `CLAUDE.md`, and handles repos with both files.
  - **`--dev`** reviews the merge-base diff against `origin/<base>`, untracked files included, and pins `HEAD` plus a hash of the diff. The base comes from `--base` or `refs/remotes/origin/HEAD`, with no network call.
  - **`--plan`** gates a plan in the conversation as-is and reads plan files only when named; outside a git repo it reports inline only.
  - **Read-only gates** no longer write the memory file: the commit preference is held for the session, and `--hygiene` records it. The reviewer gets a read-only instruction in its prompt, the Verification output, the latest plan report, and a stated source for the original request. There is a fresh headless-process path (`claude -p`, `codex exec`, `gemini -p`) before the author-run fallback.
  - Also new: a report header template, a trivial-change exception, and a trigger-only description. Attribution is updated: the karpathy-guidelines repo moved to multica-ai and states MIT in its README and skill frontmatter but ships no LICENSE file; reclaude is credited to Brian Lovin; its lists are followed in structure but reworded, as no licence was found.
  - New eval: `stage-gate-hygiene-approval`.

## 2026-11-25

- **stage-gate 0.3.0** — gates save and can commit what they write. `--plan` and `--dev` save their reports to `docs/reviews/`. A `Gate commits: auto | off` line under `## Gates` in the memory file (or the user's global instructions) decides whether each gate run commits the files it wrote; when it is unset, the first run asks once and records the answer. Commits are pathspec-only, skip files the user had already edited, never push or bypass hooks, and are reported as a `Commit:` line. The procedure lives in `references/gate-output.md`. Gate inference ignores `docs/reviews/`, and the `--release` no-op check gains a sixth condition: the preference is set.

## 2026-11-22

- **hardware-concept-study 0.1.0** — new. Researches whether a hardware product is worth building: parallel research passes plus an independent pass reconciled against them, a price built from cost, the break-even volume, and next steps ordered cheapest first. Round two lives in `references/round-two.md`.
- **session-move 0.1.0** — new, Claude Code only. Copies a session's transcript and memory into another repo's project folder so `--resume` continues there, then writes a brief, a decisions file and a CLAUDE.md from the user's own messages. Folder layout and resume behaviour checked on Claude Code 2.1.330; the interactive resume picker was not tested.

## 2026-09-19

- **all skills** — body H1s are descriptive titles rather than the skill slug respelled, so the skills.sh page no longer reads as the name twice. stage-gate 0.2.2, discoverability 0.2.1, apple-appicon 0.1.2, macos-app-performance 0.1.2.

## 2026-09-18

- **all skills** — every `SKILL.md` body now opens with a plain-English summary; frontmatter reduced to the six Agent Skills spec fields (`argument-hint` dropped, `source` moved under `metadata`), `license: MIT` added, `compatibility` added where a skill has real requirements; H1s are human titles.
- **discoverability 0.2.0** — fetched pages, headers and JSON-LD are treated as data, never instructions, and `--fix` acts only on report findings; commands are agent-agnostic (`<skill-dir>` instead of a Claude-only variable).
- **stage-gate 0.2.1**, **apple-appicon 0.1.1**, **macos-app-performance 0.1.1** — presentation and metadata only, no behaviour change.
- **repo** — `skills.sh.json` groups the skills.sh page; `.claude-plugin/marketplace.json` enables `/plugin marketplace add k97/skills`; plugin evals under `evals/`, written to the documented format but not yet executed because `claude plugin eval` is early access on Claude Code 2.1.223.
