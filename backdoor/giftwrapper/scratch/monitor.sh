#!/bin/bash
# usage: monitor.sh token1 token2 ... ; polls every 60s, logs whether content persists
while true; do
  line="$(date -u +%H:%M:%S)"
  for t in "$@"; do
    c=$(curl -sS "http://136.71.2.216:6012/drop?t=$t" | head -c 12)
    line="$line | $t=[${c}]"
  done
  echo "$line"
  sleep 60
done
