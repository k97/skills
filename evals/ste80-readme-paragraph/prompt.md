---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: >-
  A rewrite in STE style that keeps every fact and qualifier: Redis, up to 60% in most cases, stale data never served, automatic invalidation on write, POST /v2/import may need cache.flush(), bulk writes not tracked, TTL 300 seconds, CACHE_TTL; it notes the tension between automatic invalidation and untracked bulk writes.
---

Can you rewrite this README section 80% of the way to ASD-STE100? Reply with the rewrite.

"## Caching
Our caching layer is a robust, battle-tested solution that seamlessly integrates with your existing infrastructure. By leveraging Redis under the hood, it enables you to dramatically reduce latency — in most cases by up to 60% — while ensuring that stale data is never served to end users. It should be noted that cache invalidation is handled automatically whenever a write occurs; however, if you are utilizing the bulk import endpoint (`POST /v2/import`), you may need to manually call `cache.flush()` afterwards, since bulk writes are not currently being tracked by the invalidation hooks. Furthermore, the default TTL of 300 seconds can be overridden via the `CACHE_TTL` environment variable."
