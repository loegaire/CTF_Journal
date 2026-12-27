import json, hashlib
d=json.load(open('scratch/archive/folio11.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
probes=o['probes']; target=o['target']; want=o['answer_sha256']
print('probes',len(probes),'target',len(target),'sha',want)
pi=[None]*32; mask=[0]*32
for j in range(32):
    scores=[]
    for k in range(32):
        for m in [0,1]:
            cnt=sum(1 for x,y in probes if ((((x>>k)&1)^m)==((y>>j)&1)))
            scores.append((cnt,k,m))
    scores.sort(reverse=True)
    top=scores[0]; second=scores[1]
    pi[j]=top[1]; mask[j]=top[2]
    print('outbit',j,'best cnt',top[0],'k',top[1],'m',top[2],'second',second)
print('pi permutation',sorted(pi)==list(range(32)),'pi',pi,'mask',mask)
# verify total mismatches
mis=0
for x,y in probes:
    out=0
    for j in range(32):
        bit=((x>>pi[j])&1)^mask[j]
        out|=bit<<j
    mis+=(out^y).bit_count()
print('total probe mismatches',mis)
# decrypt targets
words=[]
for y in target:
    x=0
    for j in range(32):
        bit=((y>>j)&1)^mask[j]
        x|=bit<<pi[j]
    words.append(x)
print('words',words)
for order in ['little','big']:
    bs=b''.join(w.to_bytes(4,order) for w in words)
    print(order,bs,bs.decode('latin1'),'sha match',hashlib.sha256(bs).hexdigest()==want)
    if hashlib.sha256(bs).hexdigest()==want:
        open('scratch/archive/rec11_0_answer.txt','wb').write(bs)
