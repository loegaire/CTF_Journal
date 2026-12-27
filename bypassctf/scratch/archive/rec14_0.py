import json, hashlib, itertools
d=json.load(open('scratch/archive/folio14.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
w=o['width']; probes=o['probes']; target=o['target']; packing=o['packing']; want=o['answer_sha256']
print('width',w,'probes',len(probes),'target',len(target),'packing',packing,'sha',want)
def solve_gf2_full(rows,rhs,n):
    # solve n unknowns from all equations; return (mask_solution or None, rank)
    M=[rows[i] | (rhs[i]<<n) for i in range(len(rows))]
    r=0; piv=[]
    for col in range(n):
        pv=next((i for i in range(r,len(M)) if (M[i]>>col)&1),None)
        if pv is None: continue
        M[r],M[pv]=M[pv],M[r]
        for i in range(len(M)):
            if i!=r and ((M[i]>>col)&1): M[i]^=M[r]
        piv.append(col); r+=1
    for i in range(r,len(M)):
        if (M[i]>>n)&1 and (M[i]&((1<<n)-1))==0: return None
    if r<n: return None
    sol=0
    for i,col in enumerate(piv):
        if (M[i]>>n)&1: sol|=1<<col
    return sol
# determine functions
funcs=[]  # dict {c, lin mask over bits<i, pair or None}
for i in range(w):
    ys=probes
    # rhs for each probe
    rhs_all=[(((y>>i)&1)^((x>>i)&1)) for x,y in probes]
    if i==0:
        # unknown c
        rows=[1 for _ in probes]
        sol=solve_gf2_full(rows,rhs_all,1)
        print('bit',i,'sol',sol)
        funcs.append({'c':sol&1,'lin':0,'pair':None}); continue
    if i==1:
        rows=[1 | (((x>>0)&1)<<1) for x,y in probes]
        sol=solve_gf2_full(rows,rhs_all,2)
        print('bit',i,'sol',sol)
        funcs.append({'c':sol&1,'lin':(sol>>1)&1,'pair':None}); continue
    found=[]
    for p in range(i):
        for q in range(p+1,i):
            # features: bit0 const; bits1..i linear x0..x_{i-1}; bit i+1 quad xp*xq
            rows=[]
            for x,y in probes:
                mask=1
                for j in range(i):
                    if (x>>j)&1: mask|=1<<(1+j)
                if ((x>>p)&1) and ((x>>q)&1): mask|=1<<(1+i)
                rows.append(mask)
            sol=solve_gf2_full(rows,rhs_all,i+2)
            if sol is not None:
                found.append((p,q,sol))
    print('bit',i,'found',len(found),found[:3])
    if found:
        p,q,sol=found[0]
        funcs.append({'c':sol&1,'lin':(sol>>1)&((1<<i)-1),'pair':(p,q),'full':sol})
    else:
        funcs.append(None)
print('funcs recovered',sum(1 for f in funcs if f))
# verify function on all probes
def eval_func(i,x):
    f=funcs[i]; val=f['c']
    lin=f['lin']
    for j in range(i):
        if (lin>>j)&1 and ((x>>j)&1): val^=1
    if f['pair']:
        p,q=f['pair']
        if ((x>>p)&1) and ((x>>q)&1): val^=1
    return val ^ ((x>>i)&1)
print('verify all',all(all(eval_func(i,x)==((y>>i)&1) for i in range(w)) for x,y in probes))
# decrypt targets: invert triangular
def inv_word(y):
    x=0
    for i in range(w):
        f=funcs[i]; val=((y>>i)&1)^f['c']
        lin=f['lin']
        for j in range(i):
            if (lin>>j)&1: val^=((x>>j)&1)
        if f['pair']:
            p,q=f['pair']; val^=((((x>>p)&1)&((x>>q)&1)))
        if val: x|=1<<i
    return x
outs=[inv_word(y) for y in target]
print('outs',outs)
print('hex',[hex(v) for v in outs])
# try packing variants
cands={}
cands['le3']=b''.join(v.to_bytes(3,'little') for v in outs)
cands['be3']=b''.join(v.to_bytes(3,'big') for v in outs)
cands['le4']=b''.join(v.to_bytes(4,'little') for v in outs)
cands['le3_strip0']=cands['le3'].rstrip(b'\x00')
cands['le3_each_strip0']=b''.join(v.to_bytes(3,'little').rstrip(b'\x00') for v in outs)
for name,bs in cands.items():
    h=hashlib.sha256(bs).hexdigest()
    print(name,len(bs),repr(bs[:60]),'sha match',h==want)
    if h==want: open('scratch/archive/rec14_0_answer.txt','wb').write(bs); print('SAVED',name)
