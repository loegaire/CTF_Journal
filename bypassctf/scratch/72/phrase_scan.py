import urllib.request,urllib.error,concurrent.futures
B="http://20.207.193.56:8796"; ADMIN=open('admin_token.txt').read().strip()
words=["end-of-the-road","end-of-road","end_of_the_road","end_of_road","road/end","the-end-of-the-road","the-end","end","road","dead-end","deadend","destination","terminus","final-stop","last-stop","laststop","the-room-where-the-real-decisions-happen","room-where-real-decisions-happen","the-room-where-decisions-happen","room-where-decisions-happen","where-the-real-decisions-happen","where-real-decisions-happen","where-decisions-happen","where-the-decisions-happen","the-room-where-it-happens","room-where-it-happens","where-it-happens","real-decision","real-decisions-room","real-decisions","the-real-decisions","realdecisions","realdecisionsroom","the-room","theroom","seams","seam","inward","decision-makers","decisionmakers","the-back-office","the-backoffice","back-office-room","back-office-decisions","backoffice/decisions","backoffice/room","the-decisions-room","decisions-room","decision-room","the-decision-room","board-room","boardroom","the-boardroom","the-war-room","the-situation-room","situation-room","war-room","the-room-where","room-where","room-of-decisions","room-of-the-decisions","decisions-of-the-room","decision-hall","hall-of-decisions","great-room","room-of-the-real-decisions","the-room-of-real-decisions"]
paths=[]
for w in words:
    for p in ["/"+w, "/api/"+w, "/backoffice/"+w, "/internal/"+w, "/"+w+".html", "/"+w+".js", "/"+w+"/"]:
        paths.append(p)
paths=sorted(set(paths))
def get(p):
    h={"Cookie":"ct_session="+ADMIN,"Authorization":"Bearer "+ADMIN}
    try:
        req=urllib.request.Request(B+p,headers=h)
        with urllib.request.urlopen(req,timeout=10) as r: return p,r.status,r.read(100)
    except urllib.error.HTTPError as e: return p,e.code,e.read(80)
    except Exception as e: return p,-1,str(e)[:40].encode()
with concurrent.futures.ThreadPoolExecutor(max_workers=24) as ex:
    for p,st,b in ex.map(get,paths):
        if st!=-1 and st!=404 and b"404 Not Found" not in b:
            print("HIT",st,p,b[:100],flush=True)
print("DONE",len(paths))
