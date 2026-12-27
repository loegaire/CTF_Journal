import json, math, hashlib
d=json.load(open('scratch/ch43/folio05.json'))
def exponent_ledger(o):
    p=o['p']; cal=o['calibration']; target=o['target']; want=o.get('answer_sha256')
    g=3; n=p-1; m=math.isqrt(n)+1
    baby={}; e=1
    for j in range(m): baby.setdefault(e,j); e=e*g%p
    factor=pow(pow(g,m,p),-1,p)
    def dlog(y):
        y%=p; cur=y
        for i in range(m+1):
            if cur in baby:
                x=i*m+baby[cur]
                if x<n and pow(g,x,p)==y: return x
            cur=cur*factor%p
        return None
    es=[dlog(val) for base,val in cal]
    invs=[pow(e,-1,65536) for e in es]
    codes=[pow(t,invs[j%8],p) for j,t in enumerate(target)]
    s=''.join(chr(x) for x in codes)
    if want: print('sha match',hashlib.sha256(s.encode()).hexdigest()==want)
    return s
def rotated_bus(o):
    probes=o['probes']; target=o['target']; want=o.get('answer_sha256')
    pi=[None]*32; mask=[0]*32
    for j in range(32):
        scores=[]
        for k in range(32):
            for m in [0,1]:
                cnt=sum(1 for x,y in probes if ((((x>>k)&1)^m)==((y>>j)&1)))
                scores.append((cnt,k,m))
        scores.sort(reverse=True)
        pi[j]=scores[0][1]; mask[j]=scores[0][2]
    assert sorted(pi)==list(range(32))
    mis=0
    for x,y in probes:
        out=sum(((((x>>pi[j])&1)^mask[j])<<j) for j in range(32)); mis+=(out^y).bit_count()
    print('rotated mismatches',mis)
    words=[]
    for y in target:
        x=0
        for j in range(32):
            bit=((y>>j)&1)^mask[j]; x|=bit<<pi[j]
        words.append(x)
    bs=b''.join(w.to_bytes(4,'little') for w in words)
    if want: print('sha match',hashlib.sha256(bs).hexdigest()==want)
    return bs.decode('latin1')
a0=exponent_ledger(d['cryptograms'][0]['observations'][0]['json']); print('Exp ->',a0)
a1=rotated_bus(d['cryptograms'][1]['observations'][0]['json']); print('Rot ->',a1)
json.dump([a0,a1],open('scratch/ch43/folio05_answers.json','w'))
open('scratch/ch43/prev05.bin','w').write(a0+'\n'+a1)
