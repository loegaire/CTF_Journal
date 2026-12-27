#!/bin/bash
# usage: submit.sh <url> [max_attempts]
URL="$1"; MAX="${2:-200}"
BODY=$(node -e "console.log(JSON.stringify({url:process.argv[1]}))" "$URL")
for i in $(seq 1 "$MAX"); do
  R=$(curl -sS -m 20 -o /tmp/submit_body -w '%{http_code}' -X POST http://136.71.2.216:6012/api/report -H 'Content-Type: application/json' --data "$BODY")
  echo "$(date +%H:%M:%S) attempt $i -> $R $(cat /tmp/submit_body)"
  if [ "$R" != "429" ]; then echo "$R" > /tmp/submit_result; break; fi
  sleep 12
done
