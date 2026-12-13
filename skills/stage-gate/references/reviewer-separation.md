# Who runs the gate

Gates 1 and 2 audit work. When the agent that produced the work also runs the gate, the audit is compromised in a specific way: the reasoning behind every choice is still in context, where it reads as justification rather than as the thing under review. An agent cannot notice that it picked an interpretation silently — from the inside, the pick felt like the obvious reading.

So the reviewer should not be the author. You, the orchestrator, gather the inputs, run any checks, hand them over, and save what comes back. The reviewer only reads and reports.

## The reviewer's inputs

Give it exactly these, and nothing else:

- **The original request.** The user's own words, verbatim. In a fresh session without them, fall back in this order: the plan's stated goal (for `--dev`, the plan named in the `Artifact:` line of the plan report below), then the PR description (`gh pr view --json title,body` where available), then the branch's commit messages (`git log <merge-base>..HEAD --format=%B`). Tell the reviewer which source it is, and put it in the report header ([gate-output.md](gate-output.md)). When a plan was pasted with no separate request, say "none separate — the plan states its own goal".
- **The artifact.** The plan text — a file's contents read from disk, or the conversation's plan verbatim — or the diff and untracked files from [diff-review.md](diff-review.md).
- **The `## Verification` section** of the repo's memory file, and for `--dev` the output of running those commands, which you run before dispatch. A reviewer that can't run anything still sees whether the checks pass.
- **For `--dev`, the newest plan report this branch added** — a `docs/reviews/????-??-??-plan-*.md` listed by `git diff --name-only "$base" -- docs/reviews` or untracked there — so Lens 3 can walk its success criteria. None → say so; don't borrow one from other work.
- **This gate's checklist:** [plan-gate.md](plan-gate.md) `## Checks` and `## Output`, or [diff-review.md](diff-review.md) from `## Lens 1` on.

Do **not** give it your reasoning, your justifications, the conversation history, or a summary of why the work came out the way it did. Those are what is being audited — passing them along is precisely what defeats the gate.

Start the prompt with this line, verbatim, and put it at the top of `inputs.md` too (some CLIs place stdin before the prompt):

> You are a read-only reviewer. Return the report as your reply. Don't save it, commit, edit files, or run anything that writes; the orchestrator does that.

Ask for the gate's standard output format. Relay the verdict as it came back. Do not soften findings about your own work, and do not argue with them in the same breath as reporting them.

## Paths, strongest first

Try them in order; the report names the path that ran.

1. **A subagent** where the host dispatches them (Claude Code, and others per row 3 of [agents.md](agents.md)). Detection wins over the table: attempt dispatch before concluding it is unavailable. Label: `independent reviewer (subagent)`.
2. **A fresh headless process** given only the inputs above on stdin, with read-only tools. Put the prompt before the flags. Label: `independent reviewer (fresh process: <command>)`.
   - Claude Code: `claude -p "<prompt>" --tools "Read,Grep,Glob" < inputs.md` — run on Claude Code 2.1.340. It loads the project memory file, `## Gates` block included; `--tools` is what keeps it read-only and stops it re-running this skill.
   - Codex: `codex exec -s read-only "<prompt>" < inputs.md` — from `codex exec --help`; not run here.
   - Gemini CLI: `gemini -p "<prompt>" --approval-mode plan < inputs.md` — from `gemini --help`; not run here. Gemini overrides the approval mode in a folder it doesn't trust, so check its first line of output.

   Write `inputs.md` outside the repo (a temp directory), so it never lands in a commit.
3. **Author-run cold re-read**, when neither is available. Degrade explicitly rather than quietly:
   1. Re-read the artifact as the source of truth: a file from disk, a diff from git, a plan that exists only in the conversation from its own text, verbatim. Never gate a summary.
   2. Review it as written, not as intended. Where a finding conflicts with your memory of why you did it, the finding wins — that memory is the bias.
   3. Label the report **author-run review, no independent reviewer**, so the verdict is read at its real weight.

A cold re-read is weaker than a fresh reviewer. Say so; never present the two as equivalent.
