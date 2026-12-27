import re, json, base64, struct, random, itertools, zlib, hashlib
from collections import defaultdict, Counter

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_041.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
card=None; shards={}
for it in js:
    if it['name']=='rack-card.json': card=it['json']
    elif it['name'].startswith('shards/'):
        sid=re.search(r'shards/([A-Z0-9]+)\.bin',it['name']).group(1); shards[sid]=base64.b64decode(it['base64'])
P=card['field']; DEG=card['degree']; NC=card['value_columns']; COEF=DEG+1
print("card",card)
groups=defaultdict(list)
for sid,data in shards.items():
    tag=data[:10]; coord=data[10]; vals=[struct.unpack('>H',data[11+2*i:13+2*i])[0] for i in range(NC)]
    groups[tag].append((sid,coord,vals))
def mat_inv_mod(A):
    n=len(A)
    M=[[A[i][j]%P for j in range(n)]+[1 if i==j else 0 for j in range(n)] for i in range(n)]
    for c in range(n):
        pr=None
        for i in range(c,n):
            if M[i][c]%P: pr=i; break
        if pr is None: return None
        M[c],M[pr]=M[pr],M[c]
        inv=pow(M[c][c],-1,P); M[c]=[(v*inv)%P for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%P:
                f=M[i][c]; M[i]=[(M[i][k]-f*M[c][k])%P for k in range(2*n)]
    return [row[n:] for row in M]
def fit_from_subset(sub):
    # sub list of (sid,x,vals), exactly 8
    xs=[x for _,x,_ in sub]
    V=[[pow(x,k,P) for k in range(COEF)] for x in xs]
    Vinv=mat_inv_mod(V)
    if Vinv is None: return None
    # coeff[k][col]
    coeff=[[0]*NC for _ in range(COEF)]
    for k in range(COEF):
        for col in range(NC):
            s=0
            for j in range(COEF): s=(s+Vinv[k][j]*sub[j][2][col])%P
            coeff[k][col]=s
    return coeff
def match_count(coeff, items):
    agree=[]
    for sid,x,vals in items:
        ok=True
        for col in range(NC):
            v=0; xp=1
            for k in range(COEF): v=(v+coeff[k][col]*pow(x,k,P))%P
            if v!=vals[col]%P: ok=False; break
        if ok: agree.append(sid)
    return agree
rng=random.Random(12345)
group_blocks={}; bad_ids=[]; group_info={}
for tag in sorted(groups):
    items=groups[tag]  # 12
    found=None
    idxs=list(range(len(items)))
    # try combinations until find; C(12,8)=495 so enumerate all deterministic
    for comb in itertools.combinations(range(len(items)),8):
        sub=[items[i] for i in comb]
        coeff=fit_from_subset(sub)
        if coeff is None: continue
        agree=match_count(coeff,items)
        if len(agree)>=10:
            found=(comb,coeff,agree); break
    if not found:
        print("GROUP FAILED",tag); continue
    comb,coeff,agree=found
    bad=sorted(set(sid for sid,_,_ in items)-set(agree))
    print("tag",tag,"agree",len(agree),"bad",bad,"coords",[(sid,x) for sid,x,_ in items if sid in bad])
    print("  coeff values distinct count",len(set(v for row in coeff for v in row)),"max",max(v for row in coeff for v in row))
    # verify exactly bad=2
    # bytes: rows constant first, each 20 bytes
    block=bytes(coeff[k][col] for k in range(COEF) for col in range(NC))
    print("  block len",len(block),"first32",block[:32].hex(),"last16",block[-16:].hex())
    group_blocks[tag]=block; bad_ids+=bad; group_info[tag]=(agree,bad,coeff)
print("total bad ids",len(bad_ids),"sorted",sorted(bad_ids))
# save intermediate
import pickle
pickle.dump({'group_blocks':group_blocks,'bad_ids':sorted(bad_ids),'group_info':group_info,'tagorder':sorted(groups)}, open('stripe_state.pkl','wb'))
