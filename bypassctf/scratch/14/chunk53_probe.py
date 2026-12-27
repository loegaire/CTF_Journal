import re,json,itertools,base64,hashlib
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_053.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
# ---- Sealed Cargo ----
j0=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
w=j0['weights']; cap=j0['capacity']; inc=[tuple(sorted(p)) for p in j0['incompatibilities']]; n=len(w)
print("n",n,"weights",w,"cap",cap,"inc",inc)
# feasible subsets
feas=[False]*(1<<n)
for mask in range(1<<n):
    ww=0; ok=True
    for p in inc:
        if (mask>>p[0])&1 and (mask>>p[1])&1: ok=False; break
    if not ok: continue
    # weight
    s=0; mm=mask
    while mm:
        lb=mm&-mm; i=lb.bit_length()-1; s+=w[i]; mm^=lb
        if s>cap: ok=False; break
    if ok: feas[mask]=True
print("feasible subsets",sum(feas))
# DP for min containers and lex-smallest canonical vector over partition
from functools import lru_cache
full=(1<<n)-1
# precompute subsets containing lowest bit? use memo recursion over masks
memo={0:(0,())}
def best(mask):
    if mask in memo: return memo[mask]
    # anchor lowest set bit to avoid permutations of containers; canonical vector later
    lb=mask&-mask; i=lb.bit_length()-1
    rest=mask^lb
    bestv=None
    # enumerate submasks S of rest; S|lb feasible
    sub=rest
    while True:
        S=sub|lb
        if feas[S]:
            subres=best(mask^S)
            if subres is not None:
                cnt=subres[0]+1
                vec=tuple(sorted(subres[1]+(tuple(k for k in range(n) if (S>>k)&1),)))
                cand=(cnt,vec)
                if bestv is None or cand<bestv: bestv=cand
        if sub==0: break
        sub=(sub-1)&rest
    memo[mask]=bestv
    return bestv
res=best(full)
print("min containers",res[0])
print("canonical vec",res[1])
ans0=str(res[0])+"|"+";".join(",".join(map(str,c)) for c in res[1])
print("ANS0",ans0)
open('cargo53_answer.txt','w').write(ans0)
# ---- Serpentine Film ----
j1=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
W=j1['width']; rows=j1['rows']; indices=j1['indices']; alpha=j1['alphabet']; sha=j1['answer_sha256']
print("W",W,"rows",len(rows),"indices",len(indices),"alpha",alpha,"sha",sha)
print("indices max",max(indices))
# organize rows by y
byy={y:pix for y,pix,m in rows}
meta={y:m for y,pix,m in rows}
for y in range(12):
    print("y",y,"pix",byy[y],"storedmask",meta[y],"mask^17",meta[y]^17, "odd" if y%2 else "even")
# try variants
def build(rev_odd=True, mask_mode='xor', pix_op='xor', idx_mode='rowmajor'):
    grid=[]
    for y in range(12):
        pix=list(byy[y])
        if rev_odd and y%2==1: pix=pix[::-1]
        if mask_mode=='xor':
            m=meta[y]^17; pix=[p^m for p in pix]
        elif mask_mode=='stored':
            m=meta[y]; pix=[p^m for p in pix]
        elif mask_mode=='none':
            pass
        elif mask_mode=='xor17only':
            pix=[p^17 for p in pix]
        elif mask_mode=='sub':
            m=meta[y]^17; pix=[(p-m)%32 for p in pix]
        grid.append(pix)
    vals=[]
    for idx in indices:
        y,x=divmod(idx,W)
        vals.append(grid[y][x])
    return grid,vals
for rev in [True,False]:
    for mm in ['none','xor','stored','sub']:
        grid,vals=build(rev,mm)
        s=''.join(alpha[v] for v in vals)
        try:
            dec=base64.b32decode(s)
        except Exception as e:
            dec=None
        # also bitpack
        bits=''.join(format(v,'05b') for v in vals)
        packed=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8))
        cands={
          'b32str':s.encode(),
          'b32dec':dec,
          'packed':packed,
        }
        for k,b in cands.items():
            if b is not None and hashlib.sha256(b).hexdigest()==sha:
                print("MATCH",rev,mm,k,repr(b))
print("sample variants strings:")
for rev in [True,False]:
    for mm in ['none','xor','stored','sub']:
        grid,vals=build(rev,mm)
        s=''.join(alpha[v] for v in vals)
        dec=None
        try: dec=base64.b32decode(s)
        except Exception as e: dec=b'ERR:'+str(e).encode()
        print(rev,mm,"vals",vals,"s",s,"dec",dec)
