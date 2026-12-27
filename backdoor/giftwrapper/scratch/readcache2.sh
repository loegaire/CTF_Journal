#!/bin/bash
# readcache2.sh <prefix> <startk> <maxk> ; stops at first un-written entry
P="$1"; K="${2:-0}"; MAX="${3:-60}"
for k in $(seq "$K" "$MAX"); do
  B=$(curl -sS --compressed -H 'Host: cache:8080' "http://136.71.2.216:6012/studio?team=${P}_${k}&html=%3Cp%3Emiss${k}%3C%2Fp%3E" 2>/dev/null)
  OUT=$(printf '%s' "$B" | python3 -c "
import sys,re,html,base64,json
s=sys.stdin.read()
m=re.search(r'<textarea[^>]*>(.*?)</textarea>', s, re.S)
t=html.unescape(m.group(1)) if m else ''
if t.startswith('<p>') and t.endswith('</p>'):
    b=t[3:-4]
    try:
        d=base64.b64decode(b).decode('utf-8')
        print('LOG', json.dumps(json.loads(d))[:1200])
    except Exception as e:
        print('RAW', t[:200])
else:
    print('MISS', t[:60])
")
  echo "== ${P}_${k}: $OUT"
  case "$OUT" in MISS*) break;; esac
  sleep 1
done
