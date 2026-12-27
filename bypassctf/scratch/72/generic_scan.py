import sys,time,urllib.request,urllib.error
B="http://20.207.193.56:8796"
TOK=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
words=["login","logout","signin","sign-in","signout","sign-out","signup","sign-up","register","auth","account","accounts","profile","settings","preferences","home","main","index","portal","user","users","me","whoami","session","sessions","welcome","start","landing","app","controlpanel","control-panel","panel","manage","management","tools","public","private","secure","members","member","staff","admin/login","admin/settings","admin/panel","admin/console","admin/dashboard","backoffice/login","backoffice/settings","backoffice/panel","backoffice/dashboard","operator/login","ops/login","ops/settings","internal/login","internal/settings","dashboard/settings","dashboard/login","auth/login","auth/settings","user/login","user/settings","account/settings","console/settings","console/login","portal/login","portal/settings","root","superuser","moderator","mod","owner","ceo","board/login","board/settings"]
paths=list(dict.fromkeys(["/"+w for w in words] + ["/api/"+w for w in ["login","logout","signin","sign-in","signup","auth","account","settings","preferences","profile","me","session","sessions","whoami","admin/login","admin/settings","admin/session","backoffice/login","backoffice/settings","backoffice/session","internal/settings","operator/session","user/settings","account/settings","admin/panel","admin/console","backoffice/panel","staff/settings","ops/settings"]]))
print("total",len(paths),flush=True)
def get(path):
    req=urllib.request.Request(B+path, headers={"Cookie":"ct_session="+TOK})
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return r.status, r.read(400)
    except urllib.error.HTTPError as e: return e.code, e.read(400)
    except Exception as e: return -1, str(e)[:80].encode()
for p in paths:
    st,body=get(p)
    if st!=404 and b"404 Not Found" not in body and st!=-1:
        print("HIT",st,p,len(body),body[:200],flush=True)
    time.sleep(0.55)
print("DONE")
