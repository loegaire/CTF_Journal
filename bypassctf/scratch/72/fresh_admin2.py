import base64,hmac,hashlib,json,time,urllib.request,urllib.error,sys
sys.path.insert(0,'.')
from probe_client import probe, token
B="http://20.207.193.56:8796"
SEED="73c67bc2180e1e64bcbcbf33331b427a"
RELEASE="continuum-2026.12-ga"
PART="renderer-preview-seed"
SECRET=hashlib.sha256(f"{PART}:{RELEASE}:{SEED}".encode()).hexdigest()
print("secret",SECRET)
def b64u(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def canonical(o): return json.dumps(o,separators=(",",":"),sort_keys=True)
p={"email":"agent72@example.com","role":"admin","scope":"backoffice","exp":int(time.time())+7200}
c=canonical(p)
tok=b64u(c.encode())+"."+hmac.new(SECRET.encode(),c.encode(),hashlib.sha256).hexdigest()
req=urllib.request.Request(B+"/api/invite/accept",data=json.dumps({"token":tok}).encode(),headers={"Content-Type":"application/json"})
try:
    with urllib.request.urlopen(req,timeout=15) as r: st=r.status; h=dict(r.headers); body=r.read().decode()
except urllib.error.HTTPError as e: st=e.code; h=dict(e.headers); body=e.read().decode()
print("accept",st,body[:300])
sc=h.get("Set-Cookie","")
print("setcookie",sc[:250])
admin=sc.split("ct_session=")[1].split(";")[0] if "ct_session=" in sc else None
if admin:
    open("admin_token.txt","w").write(admin)
    claims=json.loads(base64.urlsafe_b64decode(admin.split('.')[1]+'='*(-len(admin.split('.')[1])%4)))
    print("claims",claims)
OP=token("operator")
KADM=token("admin")
for name,tk in [("op",OP),("admin_kid",KADM),("admin_invite",admin)]:
    if not tk: continue
    for url in ["http://orchestrator:9000/config","http://orchestrator:9000/","http://orchestrator:9000/health"]:
        st,b=probe(url,tk)
        print(f"[{name}] {url} -> {st} {b[:250]}")
        time.sleep(0.4)
