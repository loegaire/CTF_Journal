#!/bin/bash
TOKEN=$(cat access-token | tr -d '[:space:]')
BASE="https://play.nitectf.com"
H1="Authorization: Token $TOKEN"; H2="Content-Type: application/json"

fetch() { # url outfile  -> 0 on 200
  local url=$1 out=$2 try code
  for try in $(seq 1 20); do
    code=$(curl -s -m 60 -L -w '%{http_code}' -H "$H1" -H "$H2" "$url" -o "$out")
    [ "$code" = 200 ] && { sleep 2; return 0; }
    sleep 2
  done
  return 1
}

fetch "$BASE/api/v1/challenges?per_page=100" challenges/_list.json || { echo "list failed"; exit 1; }
jq -r '.data[].id' challenges/_list.json | sort -n > /tmp/ids.txt
echo "challenges: $(wc -l < /tmp/ids.txt)"

while read -r id; do
  name=$(jq -r '.data.name // empty' "challenges/$id.json" 2>/dev/null)
  [ -n "$name" ] && { echo "== $id SKIP (have $name)"; continue; }
  fetch "$BASE/api/v1/challenges/$id" "challenges/$id.json" || { echo "== $id DETAIL FAILED"; continue; }
  name=$(jq -r '.data.name' "challenges/$id.json" | tr -c 'A-Za-z0-9._-' '_' | sed 's/_*$//')
  cat=$(jq -r '.data.category' "challenges/$id.json" | tr -c 'A-Za-z0-9._-' '_')
  dir="challenges/${cat}/${name}"
  mkdir -p "$dir"
  jq '.data | {id,name,category,value,description,connection_info,files,tags,hints,solves}' "challenges/$id.json" > "$dir/meta.json"
  jq -r '.data.hints[]?.content // empty' "challenges/$id.json" > "$dir/hints.txt"
  echo "== $id $cat/$name"
  jq -r '.data.files[]?' "challenges/$id.json" | while read -r f; do
    fn=$(basename "${f%%\?*}")
    [ -s "$dir/$fn" ] && { echo "   $fn SKIP"; continue; }
    fetch "$BASE$f" "$dir/$fn" && echo "   $fn $(stat -c%s "$dir/$fn")B" || echo "   $fn FAILED"
  done
done < /tmp/ids.txt
echo ALLDONE
