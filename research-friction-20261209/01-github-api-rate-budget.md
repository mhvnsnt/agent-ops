# Friction 2026-12-09 A — GitHub API rate-budget exhaustion
[[RESEARCH-PULLIN-INDEX]]

Evidence: core budget exhausted Dec 9 00:22 CST (403 POST git/blobs, remaining 0,
memory sync failed); merge-law cron polls 58 PRs via per-PR `gh pr view`;
overnight 15-repo sweep q30min; longtail_pull 42×403 (Oct 27). Oct-19 cluster 02
covered Releases/LFS metering, NOT API budget. Live check this pass: core
4,949/5,000, GraphQL 4,965/5,000 — a consumption spike, not a lowered limit.

## Verified rules (GitHub Docs, crawled 2026-12-10 UTC)
- REST authenticated: 5,000 req/hr, ONE shared personal budget across PAT/OAuth/App-user
  tokens. GraphQL: separate 5,000 points/hr; shallow 1-connection query = 1 pt min.
  https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
  https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api
- Authenticated conditional GET (If-None-Match) → 304 does NOT count vs primary.
  https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- Secondary limits: ≤100 concurrent, ≤900 REST pts/min (mutative=5), ≤80 content-gen/min,
  ≤500/hr; unobservable, partly undisclosed. Retry-through-limit may get integration banned.
  On 403/429: honor retry-after → x-ratelimit-reset → ≥60s exponential backoff, then stop.
- `GET /rate_limit` free vs primary (once per run, not per item); headers authoritative.

## Candidates
| Candidate | License | Verdict |
|---|---|---|
| Batched GraphQL via `gh api graphql` | GitHub API | ✅ PULL IN — main win, wired below |
| `gh api --cache <ttl>` (cli/cli) | MIT | ✅ use for sweep reads; triage only, never merge authority |
| requests-cache (Python pollers, ETag revalidation) | BSD-2-Clause | 📄 pull for Python pollers (longtail-style) |
| @octokit/plugin-throttling | MIT | 📄 Node lanes only |
| gh-cached/ghx, @bounded-systems/gh, ghcache | unverified/obscure | ❌ skip — first-party pieces cover it |
| GitHub App installation token (own bucket ≤12,500/hr) | GitHub feature | 📄 RECOMMEND — durable fix, owner decision (app/key custody) |

## Wired: `gh-pr-sweep.sh` (this dir, tested live)
Budget gate (core reserve 500 for writes, GraphQL floor) → one shallow GraphQL
query per repo (`pullRequests(first:100)` + mergeable/state/review/head) →
triage table. Live test: `mhvnsnt/agent-ops` = **1 point, open=0**.
58-PR poll: ≥58 core requests → 1 GraphQL point/repo (~98% fewer, off core).
Rules: cache/sweep output NEVER authorizes a merge (fresh per-PR check first);
mergeable=UNKNOWN → recheck next cycle, no tight loop; serialize gh calls.
Queued: merge-law + overnight crons adopt sweep; ETag 304s for REST sweeps.
