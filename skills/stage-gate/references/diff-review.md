# Gate 2 — diff review lenses

Review the diff, not the codebase. Pre-existing problems outside the changed lines are out of scope (mention at most, never a finding). The single test behind all three lenses: **every changed line should trace directly to the user's request.**

## Establishing the diff

Run every command below from the repo root (`cd "$(git rev-parse --show-toplevel)"`); the `.` pathspecs otherwise cover only the current directory.

The diff is everything this branch changes against its base: commits ahead of the base, staged and unstaged edits, and untracked files. `git diff` alone misses commits; `git diff <base>...HEAD` alone misses uncommitted work; neither shows untracked files.

1. **Find the base**, without the network:
   1. the `--base <branch>` argument, as `origin/<branch>` if `git rev-parse --verify -q origin/<branch>` finds it, else the local `<branch>` (say which in the report);
   2. else `git symbolic-ref --short refs/remotes/origin/HEAD` (prints e.g. `origin/main`);
   3. else `origin/main` or `origin/master`, whichever `git rev-parse --verify -q` finds;
   4. else (no remote, or none of these exists) ask the user which branch to diff against.

   Diff against the remote-tracking ref, not the local branch, which may be stale. Don't fetch; say in the report that the base is as of the last fetch.
2. **The diff:** `base=$(git merge-base HEAD <base>)`, then `git diff "$base" -- . ':!docs/reviews'`. That compares the merge-base with the working tree, so it covers commits, staged and unstaged edits in one. If `git merge-base` fails (unrelated histories), say so and stop.
3. **Untracked files:** `git ls-files --others --exclude-standard -- . ':!docs/reviews'`, and read each one in full; they are new files the diff doesn't show. (`git add -N <path>` would make them appear in `git diff`, but it changes the index; if you use it, undo it with `git reset -- <path>` before the gate commits anything.)
4. **No diff and no untracked files** → say so and stop; there is nothing to gate.
5. `docs/reviews/` is left out above because it holds the gates' own reports.
6. **Pin it.** Record `git rev-parse --short HEAD` and a hash of the reviewed content, and put both in the report — a verdict on a tree that no longer exists is worse than no verdict:

   ```sh
   u=$(git ls-files --others --exclude-standard -- . ':!docs/reviews')
   { git diff "$base" -- . ':!docs/reviews'; printf '%s\n' "$u"; [ -n "$u" ] && printf '%s\n' "$u" | git hash-object --stdin-paths; } | git hash-object --stdin | cut -c1-12
   ```

   Verified on git 2.54: the hash changes when an untracked file's content changes.

Read every hunk. A stat summary is not a review.

## Lens 1 — Simplicity

Minimum code that solves the problem; nothing speculative.

- Features beyond what was asked.
- Abstractions serving a single call site.
- "Flexibility" or "configurability" nobody requested — options, params, indirection with one live value.
- Error handling for scenarios that cannot occur.
- Line count: if 200 lines could be 50, that is a finding even when the code works. The question to ask: "would a senior engineer call this overcomplicated?"

## Lens 2 — Surgical

Touch only what the request requires; clean up only your own mess.

- Hunks with no connection to the request: reformatting, comment "improvements", refactors of adjacent working code, style changes to lines that did not need to change.
- Style drift: new code that fights the file's existing idiom.
- Orphans **created by this diff** — imports, variables, functions the change made unused but left behind. These are findings.
- Pre-existing dead code **deleted** by this diff without being asked — also a finding (the surgical rule cuts both ways: mention dead code, don't remove it).

## Lens 3 — Verification

The work is done when verified, not when written.

- Were the repo's checks run — tests, lint, typecheck, build? The orchestrator runs the commands in the memory file's `## Verification` section before dispatch and hands the reviewer their output ([reviewer-separation.md](reviewer-separation.md)); the reviewer runs nothing. Report any check that was skipped or failed, and why.
- If the latest `--plan` report for this work is among the inputs, walk its success criteria: each one met, with evidence?
- New behavior with no test exercising it is a finding when the repo has a test suite the change plausibly belongs in.

## Output

Per finding:

```
File: src/foo.ts:12-40
Lens: Simplicity | Surgical | Verification
Guideline: <the rule it breaks>
Why: <one sentence>
Suggested action: <minimal change>
```

Close with `# | Finding | Lens | Blocks merge?` and a verdict: **Ship** (no blocking findings) or **Trim first** (blocking findings listed in order).

The orchestrator saves the report per [gate-output.md](gate-output.md); the reviewer only returns it. Nobody edits the code under review in this gate. Findings that recur across cycles are what `--hygiene` reads from `docs/reviews/` and distills into rules.

Who runs this gate: [reviewer-separation.md](reviewer-separation.md).
