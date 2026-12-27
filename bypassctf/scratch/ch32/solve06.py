import json, itertools, math
rec=json.load(open('scratch/ch32/page06.json'))
rows=rec['observations']['rows']; M=rec['observations']['check_modulus']; chk=rec['observations']['check']
mods=[]; residues=[]
P=1
for p,r in rows:
    assert p%4==3
    s=pow(r,(p+1)//4,p)
    assert s*s%p==r
    mods.append(p); residues.append((s,(-s)%p)); P*=p
print('P bits',P.bit_length(),'modulus',M,'check',chk)
def crt(rs,ms):
    x=0; mod=1
    for r,m in zip(rs,ms):
        inv=pow(mod%m,-1,m)
        t=((r-x)%m)*inv%m
        x+=mod*t; mod*=m
    return x%mod,mod
mods2=mods+[M]
for signs in itertools.product([0,1], repeat=len(rows)):
    rs=[residues[i][signs[i]] for i in range(len(rows))]+[chk]
    x,mod=crt(rs,mods2)
    # solutions N = x + k*mod < P
    if x < P:
        print('FOUND',x)
        # verify
        print(all(x*x%p==r for p,r in rows), x%M==chk)
        open('scratch/ch32/result06.txt','w').write(json.dumps(x))
        break
else:
    # maybe need N could be x with quotient? check all k for each x
    print('not direct; scanning')
    for signs in itertools.product([0,1], repeat=len(rows)):
        rs=[residues[i][signs[i]] for i in range(len(rows))]+[chk]
        x,mod=crt(rs,mods2)
        if x < P:
            print('cand',x)
