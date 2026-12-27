import sys,time,urllib.request,urllib.error
B="http://20.207.193.56:8796"
TOK=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
words=["admin","backoffice","back-office","room","rooms","decision","decisions","decision-room","boardroom","warroom","war-room","control-room","situation-room","ops","console","settings","panel","portal","internal","invite","login","index","dashboard","home","manage","management","hq","executive","staff","operators","operator","probe","health","status","config","flag","secret","secrets"]
paths=[]
for w in words:
    paths.append(f"/{w}.html"); paths.append(f"/{w}.htm")
for w in ["admin","backoffice","room","decisions","boardroom","control-room","ops","console","settings","panel","portal","internal","dashboard","manage","hq","flag","secret","config","main","script","client","site","auth","login","index"]:
    paths.append(f"/{w}.js")
for w in ["room","decisions","backoffice","admin","dashboard","console","ops","internal","settings","panel","portal","scripts","js","app","main","bundle","index","site","client","invite","auth"]:
    paths.append(f"/static/{w}.js")
paths.append("/static/app.js.map")
paths += ["/app.js.map","/main.js.map","/bundle.js","/assets/app.js","/assets/main.js","/assets/index.js"]
paths=list(dict.fromkeys(paths))
print("total",len(paths),flush=True)
for p in paths:
    req=urllib.request.Request(B+p, headers={"Cookie":"ct_session="+TOK})
    try:
        with urllib.request.urlopen(req, timeout=10) as r: st=r.status; body=r.read(300)
    except urllib.error.HTTPError as e: st=e.code; body=e.read(300)
    except Exception as e:
        print("ERR",p,str(e)[:60],flush=True); time.sleep(1.5); continue
    if st!=404 and b"404 Not Found" not in body:
        print("HIT",st,p,len(body),body[:200],flush=True)
    time.sleep(0.65)
print("DONE")
