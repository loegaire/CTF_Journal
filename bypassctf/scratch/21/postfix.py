import json, itertools, zlib
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq12_experiments.json'))
ops=d['operators']; faults=d['faults']; cal=d['calibration']; prog=d['program']; crc=d['crc32']
print("ops",ops,"faults",faults,"ncal",len(cal),"nprog",len(prog),"crc",hex(crc))
def rotl8(x,n): n%=8; return ((x<<n)|(x>>(8-n)))&0xff if n else x
def apply(op,a,b):
    if op=='ADD': return (a+b)&0xff
    if op=='SUB': return (a-b)&0xff
    if op=='MUL': return (a*b)&0xff
    if op=='XOR': return a^b
    if op=='ROL': return rotl8(a,b)
    if op=='MIX': return (3*a+5*b)&0xff
def ev(expr,mapping):
    st=[]
    for tok in expr:
        if isinstance(tok,int): st.append(tok)
        else:
            b=st.pop(); a=st.pop(); st.append(apply(mapping[tok],a,b))
    assert len(st)==1
    return st[0]
best=None
for perm in itertools.permutations(['ADD','SUB','MUL','XOR','ROL','MIX']):
    mp=dict(zip(ops,perm))
    matches=sum(1 for c in cal if ev(c['expression'],mp)==c['result'])
    if best is None or matches>best[0]:
        best=(matches,mp)
        print("matches",matches,"mapping",mp)
print("BEST",best)
matches,mp=best
assert matches==len(cal)-faults,(matches,len(cal)-faults)
msg=bytes(ev(e,mp) for e in prog)
print("msg bytes:",msg)
print("msg:",msg.decode('latin1'))
print("crc32",hex(zlib.crc32(msg)&0xffffffff),"target",hex(crc),"match",(zlib.crc32(msg)&0xffffffff)==crc)
# answer: decoded message, '|' tag:OPNAME pairs sorted by tag comma-separated
pairs=','.join(f"{t}:{mp[t]}" for t in sorted(ops))
print("pairs",pairs)
ans=msg.decode('latin1')+'|'+pairs
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq12_postfix_answer.txt','w').write(ans)
