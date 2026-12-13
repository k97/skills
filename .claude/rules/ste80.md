# ste80

Rules for changing `skills/ste80`, a fork of Dodaios/ste80-humanizer (MIT) at `dc94757`.

- **Keep the notices.** `skills/ste80/LICENSE` keeps the Dodaios copyright line, and `THIRD_PARTY_NOTICES.md` keeps the blader/humanizer MIT notice as long as Pass 1 follows its v5.0.0 catalog of 26 tells.
- **Keep the numbering.** Pass 1 is §1 to §26 in the blader/humanizer v5.0.0 order; Pass 2 is S1 to S15. `references/ste80-rules.md` keeps its map to the S-rules. A renamed or removed tell or rule changes SKILL.md, `references/ai-tells.md`, the README section and `scripts/ste_check.py` together.
- **Every example's After uses only facts from its Before.** Where a fix needs a fact the Before lacks, the After says so in parentheses.
- **Do not copy the ASD-STE100 specification or dictionary.** Paraphrase rules; cite single word pairs only.
- **Do not claim compliance.** The skill and the checker produce "STE style", not certified STE.
- **A checker fix starts with a failing test** in `skills/ste80/tests/`.
