import sys, json, itertools, collections, hashlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq51_textile_answer.txt').read().strip()+"\n"+open('seq51_trail_answer.txt').read().strip()
blocks=chain.get_seq(52,prev)
fd={n:d for n,d in blocks[1][1]}
cl=json.loads(fd['clouds.json'])
G=[tuple(p) for p in cl['global']]; Gset=set(G)
need=cl['matching_points']
print("global",len(G),"need",need,"nscans",len(cl['scans']))
perms=list(itertools.permutations(range(3)))
signs=list(itertools.product((1,-1),repeat=3))
out=[]
for scan in sorted(cl['scans'],key=lambda s:s['id']):
    sid=scan['id']; pts=[tuple(p) for p in scan['points']]
    sols=[]
    for perm in perms:
        for sgn in signs:
            q=[(sgn[0]*p[perm[0]], sgn[1]*p[perm[1]], sgn[2]*p[perm[2]]) for p in pts]
            cnt=collections.Counter()
            for qq in q:
                for g in G:
                    t=(g[0]-qq[0], g[1]-qq[1], g[2]-qq[2])
                    cnt[t]+=1
            for t,c in cnt.items():
                if c==need:
                    sols.append((perm,sgn,t))
    # dedupe
    sols=sorted(set(sols))
    print(sid,"npts",len(pts),"solutions",len(sols))
    for s in sols: print("   ",s)
    if len(sols)==1:
        perm,sgn,t=sols[0]
        out.append(f"{sid}:{perm[0]},{perm[1]},{perm[2]},{sgn[0]},{sgn[1]},{sgn[2]},{t[0]},{t[1]},{t[2]}")
ans=";".join(out)
print("ANSWER:",ans)
print("sha:",hashlib.sha256(ans.encode()).hexdigest())
print("want:",fd.get('answer_sha256'))
