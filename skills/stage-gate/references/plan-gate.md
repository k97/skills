# Gate 1 — plan review checklist

Run against the plan the procedure below resolves — a plan in the conversation, a plan-mode plan, or a file the user named. The gate exists because assumptions are cheapest to fix before any code exists — every unstated assumption that survives this gate becomes a `--dev` finding or a rewrite later.

## Finding the plan

In priority order:

1. **An explicit path** passed to the skill → read that file.
2. **A plan file this conversation wrote, named or referenced** → take the path and re-read the file from disk. A file beats the conversation's copy of it: if context holds only a summary, summaries smooth over exactly the hedges and half-decisions this gate looks for.
3. **A plan pasted or written in this conversation, with no file behind it** — a plan-mode plan, a proposal, or text the user pasted. That text is the artifact; gate it verbatim, not a summary of it. Don't go looking for files.
4. **Nothing in the conversation and nothing named** → if the repo's plan folders (`docs/plans/`, `docs/superpowers/plans/`, `specs/`, or wherever the memory file says plans live) hold candidates, list the newest few and ask which one. Never pick one silently: a stale plan file is worse than none.
5. **Nothing found** → say so and stop. There is nothing to gate.

**Name the artifact you gated** in the output — its path, or "plan in conversation". A gate pointed at the wrong thing should be visible in one line.

The original request the plan is checked against comes from [reviewer-separation.md](reviewer-separation.md). When the plan was pasted with no request of its own, the plan's stated goal is the request, and the interpretation check asks whether that goal admits more than one reading.

## Checks

**Assumptions surfaced.** Every assumption the plan rests on is stated explicitly. Read the plan asking "what would have to be true for this step to work?" — anything unwritten is a finding. Uncertain assumptions become questions for the user, not silent picks.

**Interpretations presented.** If the original request admits more than one reading, the plan names the readings and says which it chose and why. A plan that silently picked one interpretation of an ambiguous request fails this check even if the pick is reasonable.

**Simpler path considered.** The plan either is the simplest approach that solves the problem, or names the simpler alternative and why it was rejected. "We might need it later" is not a reason; flag it.

**Scope traces to the request.** Every planned step maps to something the user asked for. Flag speculative items: unrequested configurability, abstractions for single-use code, error handling for scenarios that cannot occur, features beyond the ask.

**Success criteria are runnable.** Each step pairs with a verification that can actually be executed or observed:

```
1. [Step] → verify: [command or observable check]
```

- "Add validation" → "tests for invalid inputs exist and pass"
- "Fix the bug" → "a test reproducing it exists and passes"
- "Refactor X" → "tests pass before and after"

"Make it work" and "verify it looks right" are weak criteria — flag them and propose a runnable replacement. Strong criteria are what let the implementation loop run without constant clarification.

## Output

Per-step table:

```
Step | Traceable to request? | Verifiable? | Notes
```

Then the findings (unstated assumptions, silent interpretation picks, speculative scope, weak criteria), then the verdict:

- **Ready to build** — no blocking findings.
- **Needs answers** — list the blocking questions, one line each, in the order they block.

The orchestrator saves the report, and commits it if the preference says to, per [gate-output.md](gate-output.md); the reviewer only returns it. Deliver the verdict and stop. Implementing is the next phase, not this gate.

Who runs this gate: [reviewer-separation.md](reviewer-separation.md).
