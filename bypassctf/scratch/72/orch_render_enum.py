import sys,time,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe
paths=["/render","/render/","/rendered","/preview","/preview/","/snapshot","/thumbnail","/screenshot","/pdf","/export","/embed","/proxy","/fetch","/visit","/browse","/page","/card","/template","/templates","/compile","/html","/markdown","/md","/content","/view","/display","/show","/render-page","/render_page","/render-url","/render/room","/room/render","/room/preview","/preview/room","/api/render","/api/preview","/api/snapshot","/api/thumbnail","/api/pdf","/api/export","/api/proxy","/api/fetch","/api/visit","/api/page","/api/view","/api/rooms","/api/room","/rooms","/room/1","/room/decisions","/decision","/decision/room","/board","/council","/chamber","/executive","/executives","/management","/leadership","/staff","/back-office","/inner","/sanctum","/innersanctum","/hq","/headquarters","/operations","/ops","/control","/command","/command-center","/war-room","/situation-room","/nucleus","/core","/brain","/vault","/warroom","/render/decisions","/preview/decisions","/preview/room","/api/render/room","/api/preview/room"]
seen=set()
for p in paths:
    if p in seen: continue
    seen.add(p)
    st,b=probe("http://orchestrator:9000"+p)
    try:
        j=json.loads(b); inner=j.get("status"); body=(j.get("body") or "")[:150].replace("\n"," "); err=j.get("error","")[:100]
    except Exception:
        inner=None; body=b[:150]; err=""
    if not (inner==404 and "Not Found" in body):
        print(f"HIT? {p:28} outer={st} inner={inner} {body!r} {err!r}", flush=True)
    else:
        print(f"404  {p}", flush=True)
    time.sleep(0.45)
print("DONE", len(seen))
