# Sources and attribution

Checked on 2026-12-13.

## Gates 1 and 2, and the coding guardrails

Adapted from the `karpathy-guidelines` skill in [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (formerly `forrestchang/andrej-karpathy-skills`, which now redirects there), itself derived from [Andrej Karpathy's observations](https://x.com/karpathy/status/2015883857489522876) on LLM coding pitfalls.

Licence: that repo states "MIT" in its README and in the skill's `license:` frontmatter, but ships no LICENSE file, and GitHub reports no licence for it. Read "MIT" here as the author's stated intent, not a licence file this skill has seen.

Gate 3 proposes copying the guardrails into users' repos, so that text is redistributed. [coding-guardrails.md](coding-guardrails.md) is a shortened rewording of upstream's four principles and its trivial-task note, and carries an attribution line that travels with every copy.

## Gate 3 — hygiene pass

The idea of a lean memory file with a verification section and rules split out by topic comes from `reclaude`, a CLAUDE.md refactoring skill by Brian Lovin. It was published at `github.com/brianlovin/claude-config` and later `github.com/brianlovin/agent-config`; both return 404 as of the date above. A mirror survives at [aiskillstore/marketplace `skills/brianlovin/reclaude`](https://github.com/aiskillstore/marketplace/tree/main/skills/brianlovin/reclaude), recording upstream commit `1a9819eb`. No licence for it was found.

No licence was found, so no passage is reproduced: the keep / move / delete lists and the target shape in [memory-hygiene.md](memory-hygiene.md) follow reclaude's structure, reworded, and are credited here. The threshold (200 lines) comes from Claude Code's documentation, not reclaude's 50/100. Gate 3 also departs from it on purpose: it proposes every change as a diff and writes only what the user approves, and it moves rules out only where the host loads them less often for it ([agents.md](agents.md)).

## Scope

These gates are the _detective_ half of the guidelines they adapt. The _preventive_ half belongs in the project's own agent memory file, always on — which is what Gate 3 offers to add as the coding-guardrails rule. This skill checks compliance at the cycle boundaries; it does not replace the always-on rules.
