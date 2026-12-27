import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/3')
from api import post
from drive import summarize
from grapheme_util import graphemes, snap

sid="54717dac-a5ec-43db-ab3b-c15e9e3a63db"
emo="🏋️‍♂️"
T0="sanity-test-999-1996-Rc1#95₾JunePreacherVeVIItwGtRB react🌖 Egypt🐛"+emo*3+"i love jasuskixd"

def mids(old,new):
    p=0
    while p<min(len(old),len(new)) and old[p]==new[p]: p+=1
    s=0
    while s<min(len(old),len(new))-p and old[len(old)-1-s]==new[len(new)-1-s]: s+=1
    return old[p:len(old)-s], new[p:len(new)-s]

def step(old, new, label):
    om, nm = mids(old,new)
    ds=sum(int(c) for c in new if c.isdigit())
    print(f"-- {label}: old_mid={om!r}({len(om)}) new_mid={nm!r}({len(nm)}) digitsum={ds}")
    assert len(om)<=8 and len(nm)<=8, "too big"
    assert ds==67, "digit sum"
    c,r=post("/sanity/api/evaluate", {"sessionId": sid, "edits": [snap(new)], "delta": True})
    s=summarize(r) if isinstance(r,dict) else r
    if isinstance(s,dict):
        print("   HTTP", c, {k:v for k,v in s.items() if k!='rules'})
        for ru in s.get('rules',[]): print("     rule", ru.get('id'), ru.get('passed'), ru.get('kind'), json.dumps(ru.get('extra'))[:150])
        if s.get('status')!='playing': raise SystemExit("LOST "+str(s.get('lossReason')))
    else:
        print("   HTTP", c, s); raise SystemExit("bad")
    return new

T=T0
T=T.replace("Rc1#95₾","Rc1#91&t=4s₾"); T=step(T0, T, "S1 tail &t=4s")
T2=T.replace("&t=4s","G0&t=4s"); T=step(T, T2, "S2 insert G0")
T2=T.replace("G0&t=4s","PgG0&t=4s"); T=step(T, T2, "S3 insert Pg")
T2=T.replace("Rc1#91PgG0","Rc1#55PgG0"); T=step(T, T2, "S4 compensate 91->55")
T2=T.replace("Rc1#55PgG0","Rc1#5xvFZjo5PgG0"); T=step(T, T2, "S5 insert xvFZjo")
T2=T.replace("xvFZjo5PgG0","watch?v=xvFZjo5PgG0"); T=step(T, T2, "S6 insert watch?v=")
T2=T.replace("watch?v=xvFZjo5PgG0","ube.com/watch?v=xvFZjo5PgG0"); T=step(T, T2, "S7a insert ube.com/")
T2=T.replace("ube.com/watch","www.youtube.com/watch"); T=step(T, T2, "S7b insert www.yout")
T2=T.replace("www.youtube.com/watch","https://www.youtube.com/watch"); T=step(T, T2, "S8 insert https://")
print("FINAL:", T)
