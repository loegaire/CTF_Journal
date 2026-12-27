import json, itertools, collections
ct=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq10_compound-traces.json'))
tr=ct['traces']; print("ntraces",len(tr),"regs",ct['registers'])
perms=[(0,2,1)]; masks=[213,16,128]
def decode(hexstr):
    b=bytes.fromhex(hexstr); ins=[]
    assert len(b)%3==0
    for i in range(0,len(b),3):
        op=b[i]^masks[0]; field1=b[i+1]^masks[1]; field2=b[i+2]^masks[2]
        # serialized order opcode, b, a
        opc=op; bb=field1; aa=field2
        ins.append((opc,aa,bb))
    return ins
for t in tr[:3]:
    ins=decode(t['packed_stream'])
    print("trace instrs",len(ins),ins)
# check a in 0..15, opcodes set
allops=set(); oks=0
for t in tr:
    for opc,a,b in decode(t['packed_stream']):
        allops.add(opc)
        if 0<=a<16: oks+=1
print("opcodes seen",sorted(allops),"a ok",oks)
# ops implementations
def rotl8(x,n): return ((x<<n)|(x>>(8-n)))&0xff if n else x
OPS=['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']
def apply(regs,opc,a,b,opname):
    if opname=='XOR': regs[a]^=b
    elif opname=='ADD': regs[a]=(regs[a]+b)&0xff
    elif opname=='ROL': regs[a]=rotl8(regs[a],b%8)
    elif opname=='SWAP': regs[a],regs[b]=regs[b],regs[a]
    elif opname=='MIX': regs[a]=(regs[a]+regs[b])&0xff
    elif opname=='MUL': regs[a]=(regs[a]*(b|1))&0xff
    elif opname=='XORMIX': regs[a]^=regs[b]
def run(before,ins,mapping):
    regs=list(before)
    for opc,a,b in ins:
        apply(regs,opc,a,b,mapping[opc])
    return regs
opcodes=sorted(allops)
# pre-decode
decoded=[(bytes.fromhex(t['before']),decode(t['packed_stream']),bytes.fromhex(t['exported_after'])) for t in tr]
print("decoded traces",len(decoded))
counts=collections.Counter()
cands=[]
for perm in itertools.permutations(OPS):
    mapping=dict(zip(opcodes,perm))
    good=True
    for before,ins,exp in decoded:
        res=run(before,ins,mapping)
        if sorted(res)!=sorted(exp): good=False; break
    if good:
        cands.append(mapping)
        print("SEMANTIC CANDIDATE:",mapping)
print("num candidates",len(cands))
