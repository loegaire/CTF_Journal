import json, collections
obs=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq6_observations.json'))
probes=obs['probes']; target=obs['target']; tsha=obs['answer_sha256']
print("nprobes",len(probes),"lens",[(len(a),len(b)) for a,b in probes],"target len",len(target))
p=251
# test on probe 0: assign (m,c) both ways
for sw in [0,1]:
    m=probes[0][sw]; c=probes[0][1-sw]
    best=[]
    for P in range(5,11):
        for a in range(p):
            r=[(c[i]-m[i]-a*c[i-1])%p for i in range(1,64)]
            # r[i-1] should equal k[(i)%P]; periodicity: r[i] == r[i+P] for i>=1
            mism=sum(1 for i in range(len(r)-P) if r[i]!=r[i+P])
            if mism<=2: best.append((mism,P,a))
    best.sort()
    print("swap",sw,"top:",best[:10])
