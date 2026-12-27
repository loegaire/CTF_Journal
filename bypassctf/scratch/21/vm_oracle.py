import sys, json, itertools
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq35_parity_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq35_spectrum_answer.txt').read().strip()
blocks=chain.get_seq(36,prev)
rec,files=blocks[0]; fd={n:d for n,d in files}
cal=json.loads(fd['calibration.json']); prog=json.loads(fd['program.json'])
traces=cal['compound_traces']
opcodes=sorted({ins[0] for t in traces for ins in t['instructions']})
print("opcodes",opcodes)
before=[[b for b in bytes.fromhex(t['before'])] for t in traces]
exported=[bytes.fromhex(t['exported_after']) for t in traces]
instrs=[t['instructions'] for t in traces]
NAMES=["XOR","ADD","ROL","SWAP","MIX","MUL","XORMIX"]
M256=255
def apply_op(state, name, a, b):
    if name=="XOR": state[a]^=b
    elif name=="ADD": state[a]=(state[a]+b)&M256
    elif name=="ROL":
        s=b%8; v=state[a]
        state[a]=((v<<s)|(v>>(8-s)))&M256 if s else v
    elif name=="SWAP": state[a],state[b]=state[b],state[a]
    elif name=="MIX": state[a]=(state[a]+state[b])&M256
    elif name=="MUL": state[a]=(state[a]*(b|1))&M256
    elif name=="XORMIX": state[a]^=state[b]
    else: raise Exception(name)
def simulate(init, inslist, mp):
    st=list(init)
    for op,a,b in inslist: apply_op(st, mp[op], a, b)
    return st
import time
t0=time.time()
found=[]
NTR=len(traces); NREG=20
for perm in itertools.permutations(NAMES):
    mp=dict(zip(opcodes, perm))
    # simulate all traces
    A=[simulate(before[t], instrs[t], mp) for t in range(NTR)]
    # find for each export slot j candidate canonical k
    ok=True; cand=[]
    for j in range(NREG):
        ks=[k for k in range(NREG) if all(A[t][k]==exported[t][j] for t in range(NTR))]
        if not ks: ok=False; break
        cand.append(ks)
    if ok:
        found.append((mp, cand))
        print("FOUND mapping:",mp, "cand sizes",[len(c) for c in cand])
print("done in",round(time.time()-t0,1),"found",len(found))
for mp,cand in found:
    print("mapping", {k:mp[k] for k in sorted(mp)})
    print("candidate lists:",cand)
