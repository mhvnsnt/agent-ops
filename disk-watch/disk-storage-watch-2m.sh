#!/usr/bin/env bash
set -euo pipefail
source "$HATCH_HOOK_RUNTIME"

usage="$(df -P /home/hatch | awk 'NR==2 {gsub(/%/, "", $5); print $5}')"
now="$(date +%s)"
state_file="$HATCH_HOOK_STATE_DIR/last_wake"
last=0
if [[ -f "$state_file" ]]; then
  last="$(cat "$state_file" 2>/dev/null || echo 0)"
fi
case "$last" in
  ''|*[!0-9]*) last=0 ;;
esac
age=$((now - last))

log "disk check" "{\"usage_pct\":$usage,\"seconds_since_last_wake\":$age}"

wake_needed=0
reason=""
if [[ "$usage" -ge 85 && "$age" -ge 900 ]]; then
  wake_needed=1
  reason="disk usage ${usage}% is at or above 85%"
elif [[ "$usage" -ge 75 && "$age" -ge 3600 ]]; then
  wake_needed=1
  reason="disk usage ${usage}% is at or above 75%"
fi

if [[ "$wake_needed" -eq 1 ]]; then
  if [[ "${HATCH_HOOK_DRY_RUN:-0}" != "1" ]]; then
    printf '%s\n' "$now" > "$state_file"
  fi
  wake "$reason" "{\"usage_pct\":$usage}"
else
  silent "disk usage ${usage}% does not need an agent run yet" "{\"usage_pct\":$usage,\"seconds_since_last_wake\":$age}"
fi
