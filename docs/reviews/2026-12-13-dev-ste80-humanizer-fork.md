# --dev review: ste80-humanizer/fork

- Artifact: `git diff main...HEAD -- . ':!docs/reviews'` (3 commits; commit 1 `f4eb8f8` is a verbatim upstream import, so the review covers `f4eb8f8..HEAD`, plus the repo-integration files)
- Pinned ref: `0da15d4a2562423cb0b039ad2c9edb7f623e39ba`
- Reviewer: independent (fresh subagent, no author context)

## Verification run

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/ste80/tests -v`: 54 tests, OK
- `npx -y skills-ref validate skills/ste80`: Valid skill
- `claude plugin validate .`: Validation passed (`pathsNotRead` notes appear for all seven entries, not only ste80)
- `skills.sh.json`, `.claude-plugin/marketplace.json`: parse as JSON
- `bash -n skills/*/scripts/*.sh`: clean
- README `#credits-6` anchor: correct (ste80's is the 7th `## Credits` heading)
- Not run: `/validate-skills` (skill command, not available to a subagent); `npx skills add k97/skills --list` (needs the pushed repo)
- Probed the checker against the upstream copy (`git show f4eb8f8:skills/ste80/scripts/ste_check.py`) with small inputs, results below

## Findings

```
File: skills/ste80/scripts/ste_check.py:189-216 (IRREGULAR_PARTICIPLES, is_participle)
Lens: Verification
Guideline: a "fix" must not silently lose detection the old checker had; new behavior needs a test
Why: passive detection now accepts only "-ed" words and a closed irregular list, so "was overwritten", "is woven" and "is proven" (all flagged by upstream) no longer flag; the CHANGELOG lists only gains and no test guards irregular participles outside the list.
Suggested action: keep the old -en/-wn suffix match as a fallback behind NOT_PARTICIPLE (or extend the list), and add one test with "was overwritten" / "is proven".
```

```
File: skills/ste80/scripts/ste_check.py:270 (HEDGE_FAMILIES "up to")
Lens: Verification
Guideline: new detection should not add false positives the old checker did not have
Why: `--compare` now treats any "up to" as a qualifier, so "Sign up to the mailing list" -> "Join the mailing list" reports "qualifier 'up to' ... has no counterpart" (upstream: 0 findings).
Suggested action: require a number after it, e.g. `up to(?=\s+\d)`, and add the phrasal case to test_detection.py.
```

```
File: skills/ste80/references/ste80-rules.md:142,146,152
Lens: Surgical
Guideline: README and references restate skill claims, so a fix lands in all of them (skill-authoring rule)
Why: the §15 "Common swaps" table still lists however -> but, ensure -> make sure and provide -> give unqualified, while §6 of the same file (line 73), word-swaps.md, the checker and the CHANGELOG now make these strict-only; the commit message says "however is strict-only in ste80-rules.md".
Suggested action: mark the three rows "(strict)" the way word-swaps.md marks "however".
```

```
File: CHANGELOG.md:18
Lens: Verification
Guideline: run it before you ship it; claims match behavior
Why: "Strict mode allows 'could' as the past of 'can'" overstates the checker, which still flags every "could" under --strict ("The pump could not start." gives a `word` finding); only the message changed.
Suggested action: reword to "strict mode's 'could' message allows the past of 'can'" or similar.
```

```
File: skills/ste80/references/word-swaps.md (removed row "| sufficient | sufficient (approved) |")
Lens: Surgical
Guideline: touch only what the request requires
Why: drive-by deletion not mentioned in the commit message or CHANGELOG; harmless, since "adequate | sufficient" still carries the fact.
Suggested action: none required; note it in the CHANGELOG or restore the row.
```

Note (not a file finding): commit `0da15d4`'s message says "nine evals under evals/ste80-*"; there are eight.

Simplicity: the checker grows by about 300 lines, but most of it replaces three duplicated front-matter/fence parsers with `classify_lines` and adds word lists the commit names. `HEDGE_FAMILIES` is the most complex addition and is used by the qualifier-counting feature the commit describes. No speculative options, flags or single-use abstractions found. The integration touches exactly the five places the skill-authoring rule requires (version, CHANGELOG, skills.sh.json, marketplace.json, evals) plus CLAUDE.md, README and one rule file.

| # | Finding | Lens | Blocks push? |
| --- | --- | --- | --- |
| 1 | Passive check loses irregular participles upstream caught (overwritten, woven, proven); untested | Verification | No |
| 2 | `--compare` "up to" false positive on phrasal "sign up to" | Verification | No |
| 3 | ste80-rules.md §15 table still lists however/ensure/provide as unqualified swaps | Surgical | No |
| 4 | CHANGELOG overstates strict "could" handling | Verification | No |
| 5 | Unmentioned removal of the "sufficient" row in word-swaps.md | Surgical | No |

**Verdict: Ship.** No blocking findings. Findings 1 to 3 are cheap and worth fixing before publish; each checker fix starts with a failing test per `.claude/rules/ste80.md`.
