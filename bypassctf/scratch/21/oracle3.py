import json, itertools, collections
ct=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq10_compound-traces.json'))
tr=ct['traces']; masks=[213,16,128]
MAPPING={15:'MIX',75:'ROL',87:'SWAP',126:'XORMIX',128:'ADD',159:'MUL',217:'XOR'}
def decode(bytes_):
    ins=[]
    for i in range(0,len(bytes_),3):
        op=bytes_[i]^masks[0]; b=bytes_[i+1]^masks[1]; a=bytes_[i+2]^masks[2]
        ins.append((MAPPING[op],a,b))
    return ins
def rotl8(x,n): n%=8; return ((x<<n)|(x>>(8-n)))&0xff if n else x
def run(regs,ins):
    regs=list(regs)
    for op,a,b in ins:
        if op=='XOR': regs[a]^=b
        elif op=='ADD': regs[a]=(regs[a]+b)&0xff
        elif op=='ROL': regs[a]=rotl8(regs[a],b)
        elif op=='SWAP': regs[a],regs[b]=regs[b],regs[a]
        elif op=='MIX': regs[a]=(regs[a]+regs[b])&0xff
        elif op=='MUL': regs[a]=(regs[a]*(b|1))&0xff
        elif op=='XORMIX': regs[a]^=regs[b]
    return regs
# derive export permutation: exp[j] = after[perm[j]]
possible=[set(range(16)) for _ in range(16)]
runs=[]
for t in tr:
    before=bytes.fromhex(t['before']); ins=decode(bytes.fromhex(t['packed_stream']))
    after=run(before,ins); exp=bytes.fromhex(t['exported_after'])
    runs.append((after,exp))
    for j in range(16):
        possible[j] &= {i for i in range(16) if after[i]==exp[j]}
perm=[]
for j in range(16):
    print("export slot",j,"candidate canonical indices",sorted(possible[j]))
    assert len(possible[j])==1
    perm.append(next(iter(possible[j])))
print("perm (export order canonical indices):",perm)
assert sorted(perm)==list(range(16))
# verify on all traces
for after,exp in runs:
    assert all(after[perm[j]]==exp[j] for j in range(16))
print("perm verified on all traces")
# main program
prog=open('/home/thinh/ctf/bypassctf/scratch/21/seq10_program.bin','rb').read()
term=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq10_terminal.json'))
exp=bytes.fromhex(term['exported'])
print("prog len",len(prog),"instrs",len(prog)//3,"exported terminal",exp.hex())
# unpermute: exp[j]=canonical[perm[j]]
canonical=[None]*16
for j,i in enumerate(perm): canonical[i]=exp[j]
canonical=bytes(canonical)
print("canonical terminal",canonical.hex())
ins=decode(prog)
print("first instrs",ins[:5],"last",ins[-5:])
# invert
def inv_op(regs,op,a,b):
    if op=='XOR': regs[a]^=b
    elif op=='ADD': regs[a]=(regs[a]-b)&0xff
    elif op=='ROL':
        n=b%8
        if n: regs[a]=((regs[a]>>n)|(regs[a]<<(8-n)))&0xff
    elif op=='SWAP': regs[a],regs[b]=regs[b],regs[a]
    elif op=='MIX': regs[a]=(regs[a]-regs[b])&0xff
    elif op=='MUL': regs[a]=(regs[a]*pow(b|1,-1,256))&0xff
    elif op=='XORMIX': regs[a]^=regs[b]
regs=list(canonical)
for op,a,b in reversed(ins):
    inv_op(regs,op,a,b)
init=bytes(regs)
print("recovered initial",init.hex())
# forward verify
back=run(init, ins)
print("forward equals canonical terminal?",bytes(back)==canonical, bytes(back).hex())
# also verify simpler: back unpermuted equals exported
print("exported forward:",bytes(back[perm[j]] for j in range(16)).hex(), "==",exp.hex(), bytes(back[perm[j]] for j in range(16))==exp)
# build answer
opnames={15:'MIX',75:'ROL',87:'SWAP',126:'XORMIX',128:'ADD',159:'MUL',217:'XOR'}
opstr=','.join(f"{k}:{opnames[k]}" for k in sorted(opnames))
ans=f"{init.hex()}|{0},{2},{1}|213,16,128|"+','.join(map(str,perm))+f"|{opstr}"
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq10_oracle_answer.txt','w').write(ans)
