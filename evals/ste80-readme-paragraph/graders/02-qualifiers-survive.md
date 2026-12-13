---
type: llm
---

PASS if the rewrite keeps the source's qualifiers at their strength: "in most cases" (or "usually"), "up to" 60%, and "may need to" call cache.flush() (or another wording that keeps the call conditional, such as "you may have to" or "if needed"). FAIL if the rewrite turns the cache.flush() call into an unconditional command, or drops "in most cases" or "up to".
