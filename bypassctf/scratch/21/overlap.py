import json, hashlib
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq4_observations.json'))
recs=d['records']; indices=d['indices']; target=d['answer_sha256']
print("nrecs",len(recs),"nidx",len(indices),"target",target)
print("lengths",set(len(c) for _,_,c in recs))
def test(name, fn):
    src=[None]*101; conflicts=0
    for s,r,cells in recs:
        for i in range(16):
            pos=(s+i)%101
            val=fn(i,r,cells)
            if src[pos] is None: src[pos]=val
            elif src[pos]!=val: conflicts+=1
    filled=sum(1 for x in src if x is not None)
    print(name,"conflicts",conflicts,"filled",filled)
    return src
convs={
 'cells[(i+r)%16]': lambda i,r,c: c[(i+r)%16],
 'cells[(i-r)%16]': lambda i,r,c: c[(i-r)%16],
 'cells[i]': lambda i,r,c: c[i],
 'cells[(i+ (16-r))%16]': lambda i,r,c: c[(i+(16-r))%16],
}
for name,fn in convs.items():
    src=test(name,fn)
    if all(x is not None for x in src):
        ans=','.join(str(src[i]) for i in indices)
        h=hashlib.sha256(ans.encode()).hexdigest()
        print("  candidate answer:",ans[:100],"sha match:",h==target)
