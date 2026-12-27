import json, itertools, hashlib
d=json.load(open('scratch/archive/folio16.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
alpha=o['alphabet']; probes=o['probes']; target=o['target']; length=o['length']; want=o['answer_sha256']
print('alpha',len(alpha),'probes',len(probes),'target len',len(target),'length',length,'sha',want)
def blocks(s,n=7): return [s[i:i+n] for i in range(0,len(s),n)]
def find_perm(Pstrs,Cstrs):
    Pairs=[]
    for ps,cs in zip(Pstrs,Cstrs):
        for pb,cb in zip(blocks(ps),blocks(cs)):
            Pairs.append((pb,cb))
    best=[]
    for perm in itertools.permutations(range(7)):
        mp={}; inv={}; ok=True
        for pb,cb in Pairs:
            for j in range(7):
                k=pb[perm[j]]; v=cb[j]
                if k in mp:
                    if mp[k]!=v: ok=False; break
                else:
                    if v in inv: ok=False; break
                    mp[k]=v; inv[v]=k
            if not ok: break
        if ok:
            best.append((perm,mp,len(mp)))
    return best
for direction,(A,B) in [('first_plain',([p[0] for p in probes],[p[1] for p in probes])),('second_plain',([p[1] for p in probes],[p[0] for p in probes]))]:
    sols=find_perm(A,B)
    print(direction,'solutions',len(sols),[(s[0],len(s[1])) for s in sols[:5]])
    if len(sols)==1:
        perm,mp,_=sols[0]
        print('FOUND dir',direction,'perm',perm,'map size',len(mp))
        # decrypt target assuming target is ciphertext C
        tb=blocks(target)
        # build inverse map cipher->plain
        inv={v:k for k,v in mp.items()}
        plain_blocks=[]
        for cb in tb:
            pb=['?']*7
            for j in range(7):
                if cb[j] in inv: pb[perm[j]]=inv[cb[j]]
            plain_blocks.append(''.join(pb))
        pt=''.join(plain_blocks)
        print('decrypted target symbols:',pt,'len',len(pt))
        # try conversions
        idx=[alpha.index(ch) if ch in alpha else None for ch in pt]
        print('symbol indices',idx)
        # pack 5-bit values MSB first
        bits=''.join(format(v,'05b') for v in idx if v is not None)
        raw=int(bits,2).to_bytes((len(bits)+7)//8,'big') if bits else b''
        print('5bit pack bytes',raw)
        # try truncation to length 32 symbols -> 20 bytes?
        bits32=''.join(format(v,'05b') for v in idx[:32])
        raw32=int(bits32,2).to_bytes((len(bits32)+7)//8,'big')
        print('first32 symbols 5bit bytes',raw32)
        # also try alphabet-index as bytes directly
        tryb=bytes([v for v in idx if v is not None])
        print('idx bytes',tryb)
        for name,bs in [('full',raw),('trunc32',raw32),('idx',tryb),('pt_ascii',pt.encode())]:
            h=hashlib.sha256(bs).hexdigest()
            print(name,'sha match',h==want, h)
            if h==want:
                open('scratch/archive/rec16_0_answer.txt','wb').write(bs)
