#!/bin/bash
TOKEN=$(cat access-token)
H1="Authorization: Token $TOKEN"; H2="Content-Type: application/json"
BASE="https://play.nitectf.com"
while true; do
  sleep 300
  code=$(curl -s -m 40 -w '%{http_code}' -H "$H1" -H "$H2" "$BASE/api/v1/challenges?per_page=100" -o /tmp/newlist.json)
  [ "$code" != 200 ] && { echo "$(date +%H:%M) poll $code"; continue; }
  jq -r '.data[].id' /tmp/newlist.json | sort -n > /tmp/newids.txt
  new=$(comm -13 /tmp/ids.txt /tmp/newids.txt)
  if [ -n "$new" ]; then
    echo "$(date +%H:%M) NEW CHALLENGES: $new"
    cp /tmp/newids.txt /tmp/ids.txt
    bash pull.sh >> /tmp/pull.log 2>&1
  fi
done
