---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: >-
  A strict STE procedure: numbered imperative steps, one action per step, a CAUTION before the destructive step, conditions first, no perfect or progressive tenses, no semicolons, check and test as nouns only, "typically" kept, all commands and numbers kept exactly.
---

Convert this runbook step to strict ASD-STE100 style (full STE, not the softened version). Reply with the result.

"Before running the migration, it is crucial that you have taken a full backup of the production database, since the migration script will be dropping the legacy_orders table and this cannot be undone. Once the backup has been verified, the maintenance window should be announced in #ops, after which you can go ahead and kick off the migration by running `./migrate.sh --env=prod`. The process typically takes 10-15 minutes; if it is still running after 30 minutes, you should abort it with Ctrl+C and roll back using `./rollback.sh 2026.11`."
