import json, itertools, collections
bench=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq10_bench.json'))
p=65539; cal=bench['tag_calibration']; tf=bench['tag_faults']
print("cal len",len(cal),"faults",tf,"want",len(cal)-tf)
best=[]
for (x1,t1),(x2,t2) in itertools.combinations(cal,2):
    if x1==x2: continue
    g=(t2-t1)*pow((x2-x1)%p,-1,p)%p
    if g==0: continue
    b=(t1-g*x1)%p
    cnt=sum(1 for x,t in cal if (g*x+b)%p==t%p)
    best.append((cnt,g,b))
best.sort(reverse=True)
seen=set(); uniq=[]
for cnt,g,b in best:
    if (g,b) not in seen: seen.add((g,b)); uniq.append((cnt,g,b))
print("top affine candidates:",uniq[:10])
cnt,g,b=uniq[0]
print("chosen count",cnt,"gain",g,"bias",b,"expected",len(cal)-tf)
assert cnt==len(cal)-tf
# list which pairs are good
print("good/bad:")
for x,t in cal:
    print(" ",x,t,"good" if (g*x+b)%p==t%p else "BAD")
open('/home/thinh/ctf/bypassctf/scratch/21/mirrors_params.json','w').write(json.dumps({'p':p,'gain':g,'bias':b}))
