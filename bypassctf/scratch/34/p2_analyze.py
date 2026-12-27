import json, hashlib
r=json.load(open('/home/thinh/ctf/bypassctf/scratch/34/records/seq1_rec1.json'))
print(r['record']); print(r['specification']); print()
obs=r['observations'][0]['json']
print('keys',obs.keys(),'p',obs['p'],'nshares',len(obs['shares']),'target',obs.get('answer_sha256'))
p=obs['p']; shares=obs['shares']
valid=[]
for i,(A,B,C) in enumerate(shares):
    xs=[x for x in range(1,101) if (x*x+17*x+9)%p==A and (x*x*x+3*x)%p==B]
    xs2=[x for x in range(1,101) if (x*x+17*x+9)%p==A]
    valid.append((i,A,B,C,xs,xs2))
    print(i,'A',A,'B',B,'C',C,'xs(both)',xs,'xs(A only)',xs2[:5])
