#!/bin/bash
# keep chunks + res token alive
TOKENS="$1"; RES="$2"; CODE="$3"
while true; do
  node scratch/redeploy.js "$CODE" "$TOKENS" >> /tmp/keepalive.log 2>&1
  curl -sS "http://136.71.2.216:6012/drop?t=$RES" -o /dev/null
  echo "$(date -u +%H:%M:%S) keepalive done" >> /tmp/keepalive.log
  sleep 120
done
