#!/bin/bash
# oracle-bannon runner recovery — diagnostic + start service. Deletes nothing.
echo "=== host ==="; hostname; date
echo "=== disk ==="; df -h / /home 2>/dev/null
echo "=== runner units ==="
systemctl list-unit-files --no-pager 2>/dev/null | grep -i runner || echo "no runner unit files"
systemctl list-units --all --no-pager 2>/dev/null | grep -i runner || echo "no runner units loaded"
echo "=== runner processes ==="
ps aux | grep -iE "Runner\.(Listener|Worker)" | grep -v grep || echo "no runner process"
echo "=== runner install dirs ==="
ls -d /home/*/actions-runner /opt/actions-runner /home/*/runner 2>/dev/null || echo "none in usual places"
for svc in $(systemctl list-unit-files --no-pager 2>/dev/null | awk '{print $1}' | grep -iE "^actions\.runner\..*\.service$"); do
  echo "=== enabling + starting $svc ==="
  systemctl enable "$svc" 2>&1
  systemctl start "$svc" 2>&1
  sleep 5
  systemctl status "$svc" --no-pager -l 2>&1 | head -20
done
echo "=== runner process after ==="
ps aux | grep -iE "Runner\.(Listener|Worker)" | grep -v grep || echo "still no runner process"
echo "=== done ==="
