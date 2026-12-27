import sys, json, hashlib, struct
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq22_prism_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq22_carrier_answer.txt').read().strip()
blocks=chain.get_seq(23,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
j=json.loads(fd['observations.json'])
probes=j['probes']; target=j['target']; want=j['answer_sha256']
print("probes",len(probes),"target",len(target))
# out_j = in_{p[j]} XOR c_j
best_for_j=[]
for jb in range(32):
    outs=[(o>>jb)&1 for _,o in probes]
    best=[]
    for ib in range(32):
        ins=[(i>>ib)&1 for i,_ in probes]
        # c=0: match when out==in ; c=1: when out!=in
        eq=sum(1 for a,b in zip(outs,ins) if a==b)
        ne=len(probes)-eq
        if eq>=ne: best.append((eq,ib,0))
        if ne>eq: best.append((ne,ib,1))
        # include both anyway for ties
    best.sort(reverse=True)
    best_for_j.append(best)
    print(f"outbit {jb:2d}: ", best[:3])
# pick best, check bijection
p=[b[0][1] for b in best_for_j]; c=[b[0][2] for b in best_for_j]
counts=[b[0][0] for b in best_for_j]
print("match counts min/max:",min(counts),max(counts))
print("perm:",p)
print("maskbits:",c)
print("bijection:",sorted(p)==list(range(32)))
# build mask int
mask=sum(bit<<i for i,bit in enumerate(c))
# apply: out = perm(in) XOR mask where perm(in) bit j = in bit p[j]
def apply_perm(x): return sum(((x>>p[jb])&1)<<jb for jb in range(32))
invp=[0]*32
for jb,ib in enumerate(p): invp[ib]=jb
def inv_perm(y): return sum(((y>>invp[ib])&1)<<ib for ib in range(32))
# verify probes: count mismatches and bits per probe
bad_probes=[]
for idx,(inp,out) in enumerate(probes):
    pred=apply_perm(inp)^mask
    d=pred^out
    if d: bad_probes.append((idx, bin(d).count('1')))
print("probe mismatches:",len(bad_probes), bad_probes)
# decode target: in = inv_perm(out XOR mask)
raw=b''.join(struct.pack('<I', inv_perm(t^mask)) for t in target)
print("raw bytes:",raw)
msg=raw.decode('latin1')
print("msg:",msg)
print("sha256:",hashlib.sha256(raw).hexdigest(),"want:",want,"match:",hashlib.sha256(raw).hexdigest()==want)
