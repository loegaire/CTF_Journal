import json, random, hashlib
d=json.load(open('scratch/archive/folio08.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
probes=o['probes']; target=o['target']; want=o['answer_sha256']
print('probes',len(probes),'target',len(target),'sha',want)
# GF2 solve A x = b; rows list ints masks n bits, rhs bits list
def solve_gf2(rows,rhs,n):
    M=[rows[i] | (rhs[i]<<n) for i in range(len(rows))]
    r=0; piv=[]
    for col in range(n):
        pv=next((i for i in range(r,len(M)) if (M[i]>>col)&1),None)
        if pv is None: continue
        M[r],M[pv]=M[pv],M[r]
        for i in range(len(M)):
            if i!=r and ((M[i]>>col)&1): M[i]^=M[r]
        piv.append(col); r+=1
        if r==len(M): break
    # check inconsistency
    for i in range(r,len(M)):
        if (M[i]>>n)&1 and (M[i]&((1<<n)-1))==0: return None
    if len(piv)<n: return None
    sol=0
    for i,col in enumerate(piv):
        if (M[i]>>n)&1: sol|=1<<col
    return sol
random.seed(1)
a=[]; cs=[]
xs=[p[0] for p in probes]; ys=[p[1] for p in probes]
for j in range(32):
    ybit=[(y>>j)&1 for y in ys]
    best=(0,None,None)
    for trial in range(20000):
        sub=random.sample(range(len(probes)),33)
        rows=[xs[i] | (1<<32) for i in sub]
        sol=solve_gf2(rows,[ybit[i] for i in sub],33)
        if sol is None: continue
        mask=sol & ((1<<32)-1); const=(sol>>32)&1
        good=sum(1 for x,y in probes if (((mask&x).bit_count()&1)^const)==((y>>j)&1))
        if good>best[0]: best=(good,mask,const)
        if good>=95: break
    a.append(best[1]); cs.append(best[2])
    tot_good=best[0]
    print('outbit',j,'good',best[0],'of',len(probes),'mask',hex(best[1]),'const',best[2])
# find common mask m s.t. a_j ^ m are units
units=set(1<<k for k in range(32))
found=None
for k in range(32):
    m=a[0]^(1<<k)
    reps=[a[j]^m for j in range(32)]
    if all(v.bit_count()==1 for v in reps) and set(reps)==units:
        found=m; break
print('common mask',hex(found) if found is not None else None,'weight',bin(found).count('1') if found is not None else None)
if found is not None:
    m=found
    sigma=[ (a[j]^m).bit_length()-1 for j in range(32) ]
    print('sigma',sigma,'is permutation',sorted(sigma)==list(range(32)))
    # verify total mismatches across probes
    mismatch=0
    for x,y in probes:
        pred=0
        for j in range(32):
            bit=(((a[j]&x).bit_count()&1)^cs[j])
            pred|=bit<<j
        mismatch += (pred^y).bit_count()
    print('total probe bit mismatches',mismatch)
    # invert A: rows a_j (32 rows), y_j = parity(a_j&x)^cj
    # solve A x = y^c for each target
    rows=a[:]
    def decrypt(y):
        rhs=[((y>>j)&1)^cs[j] for j in range(32)]
        return solve_gf2(rows,rhs,32)
    words=[decrypt(t) for t in target]
    print('words',words)
    ok=all(w is not None for w in words)
    if ok:
        bs=b''.join(w.to_bytes(4,'little') for w in words)
        # or little-endian 32-bit word to bytes
        bs2=b''.join(w.to_bytes(4,'big') for w in words)
        print('le bytes',bs)
        print('be bytes',bs2)
        print('le ascii',bs.decode('latin1'))
        print('sha le',hashlib.sha256(bs).hexdigest()==want,'be',hashlib.sha256(bs2).hexdigest()==want)
        # maybe target words little-endian ASCII means bytes reversed per word? to_bytes little gives low byte first; done
        if hashlib.sha256(bs).hexdigest()==want:
            open('scratch/archive/rec8_1_answer.txt','wb').write(bs)
        elif hashlib.sha256(bs2).hexdigest()==want:
            open('scratch/archive/rec8_1_answer.txt','wb').write(bs2)
