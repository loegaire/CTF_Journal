import sys,time,urllib.request,urllib.error
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import probe, token
OP=token("operator")
ADMIN=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
names=["og","opengraph","meta","link-preview","link_preview","linkpreview","unfurl","unfurl-url","unfurl_url","embed-preview","embed_preview","url-preview","url_preview","page-preview","preview-url","preview_url","render-preview","render_preview","snapshot-url","snapshot_url","screenshot-url","screenshot_url","thumbnail-url","card-preview","card_preview","social-preview","social_preview","opengraph-image","og-image","og_image","share","share-preview","share_preview","fetch-preview","fetch_preview","preview-page","preview_page","link","links","previewer","previewer-url","renderer-preview","renderer_preview","renderer-preview-seed","seed-preview","preview-seed"]
print("orch",len(names),flush=True)
for n in names:
    st,b=probe("http://orchestrator:9000/"+n, OP)
    if st!=-1 and '"status":404' not in b:
        print("ORCH HIT",n,st,b[:250].replace("\n"," "),flush=True)
    time.sleep(0.45)
def eget(p):
    req=urllib.request.Request("http://20.207.193.56:8796"+p, headers={"Cookie":"ct_session="+ADMIN})
    try:
        with urllib.request.urlopen(req, timeout=12) as r: return r.status, r.read(300)
    except urllib.error.HTTPError as e: return e.code, e.read(300)
    except Exception as e: return -1, str(e)[:80].encode()
print("edge",len(names),flush=True)
for n in names:
    for p in ["/"+n,"/api/"+n]:
        st,b=eget(p)
        if st!=404 and b"404 Not Found" not in b and st!=-1:
            print("EDGE HIT",p,st,len(b),b[:200],flush=True)
        time.sleep(0.45)
print("DONE")
