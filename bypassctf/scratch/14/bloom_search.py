import re,json,sys,time
from collections import Counter,defaultdict
sys.setrecursionlimit(10000)
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_057.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
d={e['name']:e['json'] for e in obj}
sr=d['short-reads.json']; br=d['paired-reads.json']
L=sr['length']; k=sr['k']; depth=sr['nominal_depth']; anchor=sr['anchor']; reads=sr['reads']
bridges=br['bridges']
def rc(s): return s.translate(str.maketrans('ACGT','TGCA'))[::-1]
def canon(s): return min(s,rc(s))
cnt=Counter(canon(r) for r in reads)
mult={c:round(v/depth) for c,v in cnt.items() if round(v/depth)>0}
# bridge patterns
patterns=[]
for b in bridges:
    patterns.append((b['left'],b['right'],b['start_distance']))
    patterns.append((rc(b['right']),rc(b['left']),b['start_distance']))
print("bridges",len(bridges),"patterns",patterns)
def check_bridge_full(S):
    km=[S[i:]+S[:i] for i in range(0,0)]  # noop
    # circular k-mers
    SS=S+S[:k-1]
    km=[SS[i:i+k] for i in range(L)]
    okall=[]
    for b in bridges:
        left,right,D=b['left'],b['right'],b['start_distance']
        ok=False
        for pat in [(left,right),(rc(right),rc(left))]:
            A,B=pat
            # positions p where km[p]==A and km[(p+D)%L]==B
            if any(km[(p+D)%L]==B for p in range(L) if km[p]==A):
                ok=True; break
        okall.append(ok)
    return okall
chars=list(anchor)
cc=canon(anchor)
counts2=dict(mult); counts2[cc]-=1
target=L+k-1
t0=time.time(); nsol=0; nsat=0; best=[]
sat_examples=[]
# enumerate maybe up to 200000 solutions or 40 sec
MAXSOL=200000; TIMEOUT=40
stop=False
def rec(pos):
    global nsol,nsat,stop
    if stop: return
    if nsol>=MAXSOL or time.time()-t0>TIMEOUT: stop=True; return
    if pos==target:
        if ''.join(chars[-16:])==''.join(chars[:16]):
            nsol+=1
            S=''.join(chars[:L])
            ok=check_bridge_full(S)
            score=sum(ok)
            if score==len(bridges):
                nsat+=1
                if len(sat_examples)<5:
                    sat_examples.append(S)
                    print("SATISFY ALL",nsat,S[:80],flush=True)
                open('bloom_satisfy_%d.txt'%nsat,'w').write(S)
            if len(best)<0: pass
            if nsol%1000==0: print("nsol",nsol,"sat",nsat,"score",score,"time",round(time.time()-t0,1),flush=True)
        return
    suf=''.join(chars[pos-16:pos])
    for b in 'ACGT':
        idx=pos
        km=suf+b; c=canon(km)
        if counts2.get(c,0)>0:
            counts2[c]-=1; chars.append(b)
            rec(pos+1)
            chars.pop(); counts2[c]+=1
            if stop: break
rec(17)
print("done nsol",nsol,"nsat",nsat,"time",round(time.time()-t0,2),"stop",stop)
