import re,json,itertools
from collections import Counter,defaultdict
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_052.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
cp=obj[0]['json']; sv=obj[1]['json']
# use transforms found earlier (recompute simply by hardcode after check)
mods={
 'A':(2,(1,0,-1,1),(310,-411)),
 'B':(3,(0,1,1,-1),(-172,733)),
 'C':(1,(1,0,1,-1),(540,216)),
}
def toglob(frame,local):
    s,var,t=mods[frame]; p0,p1,s0,s1=var
    return (s*s0*local[p0]+t[0], s*s1*local[p1]+t[1])
rows=[]
for st in sv['stations']:
    gx,gy=toglob(st['frame'],st['local']); R=st['square_range']
    # difference line coefficients relative: equation for beacon:
    # X^2+Y^2 -2gx X -2gy Y = R - gx^2 - gy^2 = c
    rows.append({'id':st['id'],'fr':st['frame'],'g':(gx,gy),'R':R,'a':-2*gx,'b':-2*gy,'c':R-gx*gx-gy*gy})
n=len(rows)
def all_matches(X,Y):
    return [r['id'] for r in rows if (r['g'][0]-X)**2+(r['g'][1]-Y)**2==r['R']]
cand_counts=Counter(); found={}
for i in range(n):
    ri=rows[i]
    lines=[]
    for j in range(n):
        if j==i: continue
        rj=rows[j]
        A=ri['a']-rj['a']; B=ri['b']-rj['b']; C=ri['c']-rj['c']
        if A==0 and B==0: continue
        lines.append((A,B,C))
    for jj,kk in itertools.combinations(range(len(lines)),2):
        A1,B1,C1=lines[jj]; A2,B2,C2=lines[kk]
        det=A1*B2-A2*B1
        if det==0: continue
        nx=C1*B2-C2*B1; ny=A1*C2-A2*C1
        if nx%det or ny%det: continue
        X=nx//det; Y=ny//det
        if -2048<=X<=2048 and -2048<=Y<=2048:
            key=(X,Y); cand_counts[key]+=1
print("unique candidate integer beacons",len(cand_counts))
for (X,Y),pc in cand_counts.most_common(20):
    ms=all_matches(X,Y)
    print("cand",X,Y,"pairhits",pc,"nmatch",len(ms),ms)
# find candidate with exactly valid_ranges
vr=sv['valid_ranges']
twos=[(k,all_matches(*k)) for k in cand_counts if len(all_matches(*k))==vr]
print("candidates matching",vr,[(k,len(m)) for k,m in twos])
for (X,Y),ms in sorted(cand_counts.items(), key=lambda kv:-len(all_matches(*kv[0])))[:5]:
    pass
