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

- **ste80 4.2.0** — new, a maintained fork of [Dodaios/ste80-humanizer](https://github.com/Dodaios/ste80-humanizer) v4.1.0 at `dc94757` (MIT), renamed `ste80`. Removes 26 AI tells, then rewrites "80% of the way to ASD-STE100". Upstream history is in [its CHANGELOG](https://github.com/Dodaios/ste80-humanizer/blob/dc94757522792c4af70371a81a01465a6079ec28/CHANGELOG.md). Changes from upstream:
  - Examples no longer add facts. The worked example kept "Kubernetes" and "cascading restarts", dropped an invented timeout cause, and its "every fact stayed" claim is now true. Every After in SKILL.md and `references/ai-tells.md` uses only facts from its Before, or says in parentheses what the source must give. Cutting an empty claim is the default fix.
  - Checker commands are `python3 <skill-dir>/scripts/ste_check.py` (no `python` on macOS; path relative to the skill folder).
  - Checker tells: contracted "isn't just X, it's Y", "it's not a X, it's Y", "and fostering" riders, "let me know what you think", en dash as sentence glue. Curly apostrophes are normalised before matching; "let's" is a contraction in strict mode. Swap words match inflected forms (leverages, utilizing, showcased).
  - `--compare` counts each qualifier ("in most cases", "up to", "may need to", "typically", "often", "approximately") instead of passing when any hedge survives; it captures spaced units ("300 seconds" vs "300 ms"); inline code moved into a fenced block counts as kept.
  - The description credits the 26-tell catalog of blader/humanizer v5.0.0, drawn from Wikipedia's Signs of AI writing (Wikipedia has no numbered list), and leads with when to use the skill.
  - Passive, perfect and modal-passive checks need a real participle (-ed, or a listed irregular form and its prefixed forms such as "overwritten"); "is red", "is indeed", "is significant", "has often", "has children" and "is interesting" no longer match. "Up to" counts as a qualifier in `--compare` only before a number.
  - Sentence limits judge a leading "If/When/Before" clause by its main clause; Verify, Check, Ensure, Abort, Wait and Announce count as instructions.
  - Quoted text is not linted, headings are their own unit and may use "-ing", and an unclosed code fence gives an `unclosed-fence` finding instead of hiding the rest of the file. One line parser replaces three.
  - Strict STE needs an explicit request, or an STE request on procedure text.
  - "however" is a strict-mode rule only; the checker flags however, via, whether, provide and ensure only with `--strict`, so a clean 80% rewrite can exit 0.
  - Strict mode allows "could" as the past of "can" (the CAN entry of the Issue 9 dictionary, checked in a third-party reproduction). The checker still flags every "could" under `--strict`, since it cannot tell past ability from possibility, and its message now says "could" is fine as the past of "can". Strict no longer flags "main", "follow" or the month "May"; "linked to from" is not vague association.
  - Word counts treat "e.g.", `./rollback.sh` and `Ctrl+C` as one word; sentences do not split on U.S., Jan., Fig. and similar.
  - §8 dashes: one dash is weak alone, and the user's own pasted writing is the voice sample. §12 stock words: weak alone, a cluster is a tell. "It's important to note" is now listed under §4.
  - "Fiction is exempt" from "add nothing" now covers only new fiction, never a user's own story. "You already know the spec" is cut. `word-swaps.md` loses its no-op "sufficient → sufficient" row.
  - Not shipped: upstream's plugin manifests, CI workflow, AGENTS.md, README and the third-party `assets/ste100-overview.png`. The README content is a section of this repo's README; the image is linked at its source.
  - 31 new detection tests (`tests/test_detection.py`); eight evals under `evals/ste80-*`, four adapted from upstream with stricter graders and four new.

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
