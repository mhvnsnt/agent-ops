#!/usr/bin/env bash
# gh-pr-sweep.sh — rate-budget-aware PR poll (friction 2026-12-09, problem A)
# One batched GraphQL query per repo (1 point at shallow depth) instead of
# one `gh pr view` per PR on the shared core budget. Triage only:
# NEVER authorize a merge from this output — re-check the specific PR fresh.
# Usage: gh-pr-sweep.sh owner/repo [owner/repo...]
# Env: GH_SWEEP_RESERVE (core reserve, default 500), GH_SWEEP_MIN_GRAPHQL (default 50)
set -euo pipefail
[ $# -ge 1 ] || { echo "usage: $0 owner/repo [...]" >&2; exit 2; }

reserve="${GH_SWEEP_RESERVE:-500}"; min_gql="${GH_SWEEP_MIN_GRAPHQL:-50}"
# Budget gate: /rate_limit does not count against primary limit.
read -r core_left gql_left reset_at < <(gh api rate_limit --jq \
  '"\(.resources.core.remaining) \(.resources.graphql.remaining) \(.resources.core.reset)"')
echo "budget: core=$core_left graphql=$gql_left reserve=$reserve" >&2
if [ "$core_left" -lt "$reserve" ] || [ "$gql_left" -lt "$min_gql" ]; then
  echo "BUDGET-GATE: skipping poll; core resets at $(date -d "@$reset_at" -Is 2>/dev/null || echo "$reset_at")" >&2
  exit 3
fi

query='query($owner:String!,$name:String!){rateLimit{cost remaining resetAt}
 repository(owner:$owner,name:$name){pullRequests(first:100,states:OPEN){
 nodes{number isDraft mergeable mergeStateStatus headRefOid updatedAt reviewDecision}}}}'
for repo in "$@"; do
  owner="${repo%%/*}"; name="${repo##*/}"
  gh api graphql -f query="$query" -f owner="$owner" -f name="$name" --jq \
    '"\(.data.rateLimit.cost)pt left=\(.data.rateLimit.remaining) '"$repo"' open=\(.data.repository.pullRequests.nodes|length)",
     (.data.repository.pullRequests.nodes[] |
      "  #\(.number) draft=\(.isDraft) mergeable=\(.mergeable) state=\(.mergeStateStatus) review=\(.reviewDecision // "-") head=\(.headRefOid[0:8]) updated=\(.updatedAt)")'
done
