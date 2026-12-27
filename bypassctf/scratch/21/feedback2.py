import json, collections
obs=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq6_observations.json'))
probes=obs['probes']; target=obs['target']; tsha=obs['answer_sha256']
p=251; a=134; P=5
# collect residuals per residue class across all probes, for i>=1
res_by_class=collections.defaultdict(list)
for pi,(m,c) in enumerate(probes):
    for i in range(1,64):
        r=(c[i]-m[i]-a*c[i-1])%p
        res_by_class[i%P].append((r,pi,i))
for cls in range(P):
    cnt=collections.Counter(r for r,_,_ in res_by_class[cls])
    print("class",cls,"top:",cnt.most_common(4),"total",len(res_by_class[cls]))
# pick majority per class
k=[cnt.most_common(1)[0][0] for cls in range(P) for cnt in [collections.Counter(r for r,_,_ in res_by_class[cls])]]
print("k",k)
# mismatches
mism=[]
for pi,(m,c) in enumerate(probes):
    for i in range(1,64):
        r=(c[i]-m[i]-a*c[i-1])%p
        if r!=k[i%P]: mism.append((pi,i,r,k[i%P]))
print("residual mismatches i>=1:",mism)
# i=0: c[0] = m[0] + k[0] + a*IV
ivs=[]
for pi,(m,c) in enumerate(probes):
    if a%p:
        iv=((c[0]-m[0]-k[0])*pow(a,-1,p))%p
        ivs.append((pi,iv))
print("IV estimates per probe:",ivs)
print("IV counter:",collections.Counter(v for _,v in ivs))
IV=collections.Counter(v for _,v in ivs).most_common(1)[0][0]
print("IV",IV)
# decrypt target (ciphertext c=target)
m=[]
prev=IV
for i,ci in enumerate(target):
    mi=(ci - k[i%P] - a*prev)%p
    m.append(mi); prev=ci
print("plaintext ints:",m)
print("as text:",bytes(m))
try:
    s=bytes(m).decode('ascii'); print("ascii:",repr(s))
except Exception as e: print("decode err",e)
import hashlib
print("sha",hashlib.sha256(bytes(m)).hexdigest(),"target",tsha)
for cand in [bytes(m).decode('latin1'), ''.join(chr(x) for x in m), ''.join(chr(x+32) for x in m)]:
    if hashlib.sha256(cand.encode()).hexdigest()==tsha: print("SHA MATCH",repr(cand))
