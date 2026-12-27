import json, collections, itertools, math
cp=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq4_control-points.json'))
sv=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq4_surveys.json'))
ties=cp['ties']; scales=cp['scales']; valid=cp['valid_per_frame']
frames=sorted(set(t['frame'] for t in ties))
print("frames",frames)

# signed axis permutations as matrices (a,b,c,d)
perms=[]
for swap in (False,True):
    for s1 in (1,-1):
        for s2 in (1,-1):
            if not swap: perms.append((s1,0,0,s2))
            else: perms.append((0,s1,s2,0))
print("perms",perms)

def apply(M,k,loc):
    a,b,c,d=M; x,y=loc
    return (k*(a*x+b*y), k*(c*x+d*y))

hyps={}
for f in frames:
    pts=[t for t in ties if t['frame']==f]
    found=[]
    for M in perms:
        for k in scales:
            cnt=collections.Counter()
            for t in pts:
                gx,gy=t['global']; lx,ly=apply(M,k,t['local'])
                cnt[(gx-lx,gy-ly)]+=1
            for tr,c in cnt.items():
                if c>=8:
                    found.append((c,M,k,tr))
    found.sort(reverse=True)
    print("frame",f,"top hypotheses:")
    for c,M,k,tr in found[:10]:
        print("   count",c,"M",M,"scale",k,"trans",tr)
    hyps[f]=found
