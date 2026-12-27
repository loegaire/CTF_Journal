import urllib.request, urllib.error, time, json, re, sys
CK=open('/home/thinh/ctf/bypassctf/dumps/cookie_header_auth.txt').read().strip()
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
B="https://bypassctf.isdf.tech/play/"
slugs=set(x.strip() for x in open('/home/thinh/ctf/bypassctf/scratch/5/play_slugs.txt') if x.strip())
extra=["residual-signal","residual_signal","residualsignal","residual","signal","scroll","scroll-up-down","scrollupdown","scroll-up","scroll-down","updown","up-down","scrollup","scrolldown",
 "5","c5","ch5","challenge5","challenge-5","chal5","chal-5","residual-signal-5","rs","resid","res",
 "internal-ops","internal-ops-panel","internalops","internalopspanel","internal_ops_panel","ansibleforms","ansible-forms","ansible","ansible-forms-rce","ops-panel","opspanel","ops","internal","internal-ops-6","ansibleforms-6",
 "devjr","launch","start","instance","open","new","enter","play","index","list","apps","app"]
allslugs=sorted(slugs|set(extra))
print("total slugs", len(allslugs), flush=True)
hits=[]; n429=0
for i,s in enumerate(allslugs):
    attempt=0
    while True:
        try:
            r=urllib.request.Request(B+s, headers={"Cookie":CK,"User-Agent":UA,"Accept":"text/html,application/xhtml+xml"})
            with urllib.request.urlopen(r, timeout=25) as resp:
                code=resp.status; body=resp.read().decode('utf8','replace')
        except urllib.error.HTTPError as e:
            code=e.code; body=e.read().decode('utf8','replace')
        except Exception as e:
            print("ERR", s, str(e)[:80], flush=True); time.sleep(3); attempt+=1
            if attempt>2: code=-1; body=''
            else: continue
            break
        if code==429:
            n429+=1
            print("429 at", s, "sleeping 20s", flush=True); time.sleep(20); attempt+=1
            if attempt>5: break
            continue
        break
    if code not in (404,429,-1):
        hits.append((s,code,len(body)))
        print("HIT", s, code, len(body), flush=True)
        open('/home/thinh/ctf/bypassctf/scratch/5/play_hits.txt','a').write(f"{s} {code} {len(body)}\n")
    time.sleep(1.1)
print("DONE hits", hits, "429s", n429, flush=True)
