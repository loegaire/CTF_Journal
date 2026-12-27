import json, itertools, hashlib, collections
cap=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq20_captures.json'))
cc=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq20_channel-calibration.json'))
recs={r['channel']:r['captured'] for r in cap['records']}
faults=cap['faults']; bit_limit=cap['bit_limit']; target_sha=cap['sha256']
pairs_faults=cc['faults_per_channel']
print("channels",len(cc['channels']),"faults",faults,"bit_limit",bit_limit,"target sha",target_sha)
params={}
for ch in cc['channels']:
    cid=ch['channel']; p=ch['modulus']; tv=ch['test_vectors']; want=len(tv)-pairs_faults
    cands=collections.Counter()
    for (x1,y1),(x2,y2) in itertools.combinations(tv,2):
        if (x2-x1)%p==0: continue
        g=(y2-y1)*pow((x2-x1)%p,-1,p)%p
        if g==0: continue
        b=(y1-g*x1)%p
        cnt=sum(1 for x,y in tv if (g*x+b)%p==y%p)
        if cnt==want: cands[(g,b)]+=1
        elif cnt>want: print("MORE THAN WANT?",cid,cnt)
    if len(cands)!=1:
        print("channel",cid,"num exact-fit affine candidates",len(cands),cands.most_common(3))
    (g,b),_=cands.most_common(1)[0]
    params[cid]=(p,g,b)
print("calibrations found for",len(params))
# residues
res={}
for cid,(p,g,b) in params.items():
    r=((recs[cid]-b)*pow(g,-1,p))%p
    res[cid]=(p,r)
def crt(items,p):
    # items: list of (mod,rem); returns (x, M)
    x=0; M=1
    for m,r in items:
        # solve x + M*k ≡ r mod m
        k=((r-x)%m)*pow(M%m,-1,m)%m
        x=x+M*k; M*=m
    return x%M, M

order=list(params.keys())
sols=[]
for excl in itertools.combinations(order, faults):
    excl=set(excl)
    items=[res[c] for c in order if c not in excl]
    x,M=crt(items, None)
    if x < (1<<bit_limit):
        h=hashlib.sha256(x.to_bytes(19,'big')).hexdigest()
        print("candidate excl",sorted(excl),"x bits",x.bit_length(),"sha",h[:16],"match",h==target_sha)
        if h==target_sha:
            sols.append((x,sorted(excl)))
print("solutions:",len(sols))
if sols:
    N,excl=sols[0]
    print("N =",N)
    # double check consistency: excluded channels don't match N
    for c in excl:
        p,r=res[c]
        print("  excluded",c,"N mod p",N%p,"residue",r,"match",N%p==r)
    ans=f"{N}|"+','.join(excl)
    print("ANSWER len",len(ans))
    print(ans[:200])
    open('/home/thinh/ctf/bypassctf/scratch/21/seq20_chronicle_answer.txt','w').write(ans)
