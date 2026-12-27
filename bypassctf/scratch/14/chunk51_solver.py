import re,json,itertools,zlib,hashlib,math
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_051.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
# ---------- Article 0: Causal Order ----------
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
events=j['events']; prec=j['precedence']; groups=j['groups']; target_crc=j['order_crc32']
print("events",len(events),"prec",len(prec),"groups",len(groups),"crc target",target_crc)
# block ranges forced by slot sums
opts=[]
for gi,g in enumerate(groups):
    mem=g['members']; S=g['slot_sum']; W=g['weighted']
    # block positions: find contiguous block? use positions gi*4..gi*4+3
    block=list(range(gi*4,gi*4+4))
    print("group",gi,"members",mem,"sum",S,"expected block sum",sum(block),"weighted",W)
    # ranks = 1-based alphabetical member rank among members
    ranks={m:sorted(mem).index(m)+1 for m in mem}
    # all assignments of block positions to members
    good=[]
    for perm in itertools.permutations(block):
        w=sum(ranks[m]*p for m,p in zip(mem,perm))
        if sum(perm)==S and w==W:
            good.append(dict(zip(mem,perm)))
    print("  options",len(good),good)
    opts.append(good)
# combine across groups, verify precedence
solutions=[]
for combo in itertools.product(*opts):
    pos={}
    for d in combo: pos.update(d)
    if any(pos[a]>=pos[b] for a,b in prec): continue
    order=[None]*24
    for m,p in pos.items(): order[p]=m
    s=','.join(order)
    crc=zlib.crc32(s.encode())&0xffffffff
    print("candidate",s,"crc",crc,"match",crc==target_crc)
    if crc==target_crc:
        solutions.append(s)
print("solutions",len(solutions))
if len(solutions)==1:
    open('chronology51_answer.txt','w').write(solutions[0])
    print("saved chronology51_answer.txt")
# ---------- Article 1: Residue Mirror ----------
j2=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
rows=j2['rows']; sha=j2['answer_sha256']
mods=[]; rems=[]
for row in rows:
    p,S,P,a,b,q,c=row
    roots=[v for v in range(p) if (v*v-S*v+P)%p==0]
    cand=[v for v in roots if (a*v*v+b*v)%p==q and (v**3+3*v+5)%p==c]
    print("p",p,"roots",roots,"cand",cand)
    assert len(cand)==1
    mods.append(p); rems.append(cand[0])
# CRT
M=1; N=0
for p,r in zip(mods,rems):
    # combine
    inv=pow(M,-1,p)
    t=((r-N)%p)*inv%p
    N=N+M*t; M*=p
print("product",M,"bits",M.bit_length())
print("N",N,"bits",N.bit_length(),"<2^105",N<2**105)
print("sha match",hashlib.sha256(str(N).encode()).hexdigest()==sha)
# also try N mod product / possible 2^105 range? check direct
if hashlib.sha256(str(N).encode()).hexdigest()==sha:
    open('residue51_answer.txt','w').write(str(N))
    print("saved residue51_answer.txt")
else:
    for k in range(-2,3):
        cand=N+k*M
        if 0<=cand<2**105:
            print("cand",k,cand,hashlib.sha256(str(cand).encode()).hexdigest()==sha)
