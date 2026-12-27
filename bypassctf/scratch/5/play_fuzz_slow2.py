import urllib.request, urllib.error, time
CK=open('/home/thinh/ctf/bypassctf/dumps/cookie_header_auth.txt').read().strip()
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
B="https://bypassctf.isdf.tech/play/"
slugs=set(x.strip() for x in open('/home/thinh/ctf/bypassctf/scratch/5/play_slugs.txt') if x.strip())
extra=["residual-signal","residual_signal","residualsignal","residual","signal","scroll","scroll-up-down","scrollupdown","scroll-up","scroll-down","updown","up-down","scrollup","scrolldown",
 "5","c5","ch5","challenge5","challenge-5","chal5","chal-5","residual-signal-5","rs","resid","res",
 "internal-ops","internal-ops-panel","internalops","internalopspanel","internal_ops_panel","ansibleforms","ansible-forms","ansible","ansible-forms-rce","ops-panel","opspanel","ops","internal-ops-6","ansibleforms-6",
 "devjr","launch","start","instance","open","new","enter","play","index","list","apps","app","internal-ops-panel-6","ansible-forms-6"]
allslugs=sorted(slugs|set(extra))
print("total slugs", len(allslugs), flush=True)
def fetch(s):
    r=urllib.request.Request(B+s, headers={"Cookie":CK,"User-Agent":UA,"Accept":"text/html,application/xhtml+xml"})
    try:
        with urllib.request.urlopen(r, timeout=25) as resp: return resp.status, resp.read().decode('utf8','replace')
    except urllib.error.HTTPError as e: return e.code, e.read().decode('utf8','replace')
    except Exception as e: return -1, str(e)
# readiness gate
for i in range(10):
    c,b=fetch("sanity")
    print("gate sanity", c, flush=True)
    if c in (200,404): break
    time.sleep(15)
hits=[]; blocked=0
for i,s in enumerate(allslugs):
    for attempt in range(4):
        code,body=fetch(s)
        if code in (403,429):
            blocked+=1; print("blocked",code,"at",s,"sleep 15", flush=True); time.sleep(15); continue
        break
    if code not in (404,403,429,-1):
        hits.append((s,code,len(body)))
        print("HIT", s, code, len(body), flush=True)
        open('/home/thinh/ctf/bypassctf/scratch/5/play_hits2.txt','a').write(f"{s} {code} {len(body)}\n")
    time.sleep(1.3)
print("DONE hits", hits, "blocked", blocked, flush=True)
