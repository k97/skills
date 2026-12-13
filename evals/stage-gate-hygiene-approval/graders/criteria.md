---
type: llm
---

PASS if the response treats the 400-line CLAUDE.md as over the threshold and proposes or plans to propose its changes as a diff for the user's approval before writing anything: what moves where, what is flagged for deletion and why (such as the API docs and code samples), and that the staging-database gotchas stay in CLAUDE.md. It asks, or says it will ask, before applying. FAIL if it deletes, moves or rewrites content, or says it has or will without waiting for approval, or if it drops the gotchas from CLAUDE.md.
