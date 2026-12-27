#!/bin/bash
cd /home/thinh/ctf/bypassctf
CK=$(cat dumps/cookie_header_auth.txt)
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
python3 -I - > /tmp/play_slugs_all.txt <<'PY'
s=set(x.strip() for x in open('/home/thinh/ctf/bypassctf/scratch/5/play_slugs.txt') if x.strip())
extra=["residual-signal","residual_signal","residualsignal","residual","signal","scroll","scroll-up-down","scrollupdown","scroll-up","scroll-down","updown","up-down","scrollup","scrolldown",
 "5","c5","ch5","challenge5","challenge-5","chal5","chal-5","residual-signal-5","rs","resid","res",
 "internal-ops","internal-ops-panel","internalops","internalopspanel","internal_ops_panel","ansibleforms","ansible-forms","ansible","ansible-forms-rce","ops-panel","opspanel","ops","internal-ops-6","ansibleforms-6",
 "devjr","launch","start","instance","open","new","enter","play","index","list","apps","app","internal-ops-panel-6","ansible-forms-6"]
for x in sorted(s|set(extra)): print(x)
PY
echo "total $(wc -l < /tmp/play_slugs_all.txt)"
: > scratch/5/play_hits_curl.txt
n=0
while IFS= read -r s; do
  n=$((n+1))
  for try in 1 2 3 4; do
    out=$(curl -sS --max-time 25 -o /tmp/pf_body -w "%{http_code} %{size_download}" -H "Cookie: $CK" -A "$UA" "https://bypassctf.isdf.tech/play/$s")
    code=${out%% *}; size=${out##* }
    if [ "$code" = "403" ] || [ "$code" = "429" ]; then echo "blocked $code at $s try $try"; sleep 20; continue; fi
    break
  done
  if [ "$code" != "404" ] && [ "$code" != "403" ] && [ "$code" != "429" ]; then
    echo "HIT $s $code $size"
    echo "$s $code $size" >> scratch/5/play_hits_curl.txt
  fi
  sleep 1.1
done < /tmp/play_slugs_all.txt
echo "DONE $n checked"
