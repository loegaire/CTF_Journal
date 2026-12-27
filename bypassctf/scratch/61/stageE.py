import json,hashlib,hmac,struct,itertools
bp=json.load(open('scratch/61/banks_parsed.json'))
d=json.load(open('scratch/61/pt.bin'))
rows=d['rows']
# sorted coefficient vectors per bank
sortedvecs={b:sorted([tuple(v) for v in bp[str(b)]['coeffs']]) for b in range(24)}
# maybe duplicates? check
for b in range(24):
    if len(set(sortedvecs[b]))!=8: print('duplicate vectors bank',b)
def proj(vec,x,m):
    deg=len(vec)-1
    s=0
    for k,c in enumerate(vec): s += c*(x**k)*(16**(deg-k))
    return s%m
def op(name,x,y,m):
    if name=='sum': v=x+y
    elif name=='difference': v=x-y
    elif name=='product': v=x*y
    elif name=='sum_twice': v=x+2*y
    else: raise ValueError(name)
    return v%m
# group rows by bank pair
from collections import defaultdict
rowby=defaultdict(list)
for r in rows: rowby[(r['left_bank'],r['right_bank'])].append(r)
# precompute pair costs for pairs distance1/2
paircost={}
for (a,b),rs in rowby.items():
    tab=[[0]*8 for _ in range(8)]
    for sa in range(8):
        va=sortedvecs[a][sa]
        for sb in range(8):
            vb=sortedvecs[b][sb]
            cost=0
            for r in rs:
                L=proj(va,r['left_point'],r['modulus'])
                R=proj(vb,r['right_point'],r['modulus'])
                val=op(r['operation'],L,R,r['modulus'])
                if val != r['observed']%r['modulus']: cost+=r['weight']
            tab[sa][sb]=cost
    paircost[(a,b)]=tab
# DP lex tie
# after b=0: state s0 -> (cost,path)
dp={(s0,):(0,(s0,)) for s0 in range(8)}  # key tuple of states last up to2; we'll use (s_prev2, s_prev1)
# simpler do b=0, then b=1..23
dp={s0:(0,(s0,)) for s0 in range(8)}
# b=1
nd={}
for s0,(c,p) in dp.items():
    for s1 in range(8):
        cc=c+paircost[(0,1)][s0][s1]
        key=(s0,s1); cand=(cc,p+(s1,))
        if key not in nd or cand<nd[key]: nd[key]=cand
dp=nd
for b in range(2,24):
    nd={}
    for (s0,s1),(c,p) in dp.items():
        for s2 in range(8):
            cc=c+paircost[(b-1,b)][s1][s2]+paircost[(b-2,b)][s0][s2]
            key=(s1,s2); cand=(cc,p+(s2,))
            if key not in nd or cand<nd[key]: nd[key]=cand
    dp=nd
best=min(dp.values())
print('best (cost, first choices)',best[0],best[1][:10],'expected',d['minimum_weighted_disagreement'])
seq=list(best[1])
print('seq',seq)
# validate cost directly
tot=0; disagree=[]
for r in rows:
    a=sortedvecs[r['left_bank']][seq[r['left_bank']]]; b=sortedvecs[r['right_bank']][seq[r['right_bank']]]
    L=proj(a,r['left_point'],r['modulus']); R=proj(b,r['right_point'],r['modulus'])
    if op(r['operation'],L,R,r['modulus']) != r['observed']%r['modulus']:
        tot+=r['weight']; disagree.append(r)
print('direct weighted disagreement',tot,'n disagree rows',len(disagree))
# edges / partners
edges=json.load(open('scratch/61/edges.json')); E={int(k):v for k,v in edges.items()}
records=[]
ok=True
for b in range(24):
    chosen=list(sortedvecs[b][seq[b]])
    partnerinfo=None; count=0
    for m in E[b]:
        rec=m['rec']; small,large=rec[3],rec[4]
        if chosen==small: count+=1; partnerinfo=(large,rec)
        if chosen==large: count+=1; partnerinfo=(small,rec)
    if count!=1:
        print('bank',b,'partner count',count,'chosen',chosen); ok=False; continue
    partner,rec=partnerinfo
    # rec = [b,mode,rho,smaller,larger,src,dst,tag,g,area]
    records.append([b,rec[1],rec[2],chosen,partner,rec[5],rec[6],rec[7],rec[8],rec[9]])
print('all partner unique?',ok,'records',len(records))
if ok:
    js=json.dumps(records,separators=(',',':')).encode('ascii')
    print('terminal material len',len(js),'head',js[:200])
    open('scratch/61/terminal_material.json','wb').write(js)
    ct=bytes.fromhex(d['sealed_polarity_ledger']['ciphertext_hex']); want=d['sealed_polarity_ledger']['plaintext_sha256']
    key=hashlib.sha256(js).digest()
    ks=bytearray(); ctr=0
    while len(ks)<len(ct): ks.extend(hmac.new(key,struct.pack('>I',ctr),hashlib.sha256).digest()); ctr+=1
    pt=bytes(a^b for a,b in zip(ct,ks))
    print('pt len',len(pt),'sha',hashlib.sha256(pt).hexdigest(),'want',want,'MATCH',hashlib.sha256(pt).hexdigest()==want)
    print('PT repr',repr(pt[:2000]))
    try: print('TEXT',pt.decode())
    except Exception as e: print('decode err',e)
    open('scratch/61/polarity_ledger.bin','wb').write(pt)
