import json, collections, hashlib, zlib
ct=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq14_compound-traces.json'))
rec=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq14_recording.json'))
tr=ct['traces']; states=ct['states']; syms=ct['input_symbols']
out={}
for t in tr:
    key=(t['start'],t['inputs'][0])
    if key not in out: out[key]=t['outputs'][0]
inv=collections.defaultdict(list)
for s in states:
    for c in syms: inv[(c,out[(s,c)])].append(s)
votes=collections.defaultdict(collections.Counter)
for t in tr:
    inp=t['inputs']; outs=t['outputs']; k=len(inp)
    known=[None]*(k+1); known[0]=t['start']; known[k]=t['end']
    for i in range(1,k):
        cand=inv.get((inp[i],outs[i]),[])
        if len(cand)==1: known[i]=cand[0]
    for i in range(k):
        if known[i] is not None and known[i+1] is not None:
            votes[(known[i],inp[i])][known[i+1]]+=1
delta={}
for s in states:
    for c in syms:
        v=votes[(s,c)]
        delta[(s,c)]=v.most_common(1)[0][0]
# verify all traces: simulate, check end
badend=0; mism=collections.Counter(); totalsteps=0
for t in tr:
    st=t['start']; ok=True
    for i,ch in enumerate(t['inputs']):
        o=out[(st,ch)]
        if o!=t['outputs'][i]: mism[(i,)]+=1
        st=delta[(st,ch)]
        totalsteps+=1
    if st!=t['end']: badend+=1
print("traces with wrong end state:",badend,"of",len(tr),"output mismatches:",sum(mism.values()),"of",totalsteps)
# also check within-state outputs distinct
for s in states:
    assert len(set(out[(s,c)] for c in syms))==4, s
print("all states have 4 distinct outputs")
# decode recording
enc=rec['encoded']; st=rec['initial']; chars=[]
for o in enc:
    cand=[c for c in syms if out[(st,c)]==o]
    if len(cand)!=1:
        print("DECODE FAIL at",len(chars),o,st,cand); break
    c=cand[0]; chars.append(c); st=delta[(st,c)]
inp=''.join(chars)
print("decoded len",len(inp),"final state",st,"terminal",rec['terminal'],"match",st==rec['terminal'])
print("input stream:",inp)
print("crc32",hex(zlib.crc32(inp.encode())&0xffffffff),"target",hex(rec['crc32']),"match",(zlib.crc32(inp.encode())&0xffffffff)==rec['crc32'])
# serialize transition table
lines=[]
for s in states:
    for c in syms:
        lines.append(f"{s},{c},{out[(s,c)]},{delta[(s,c)]}")
table='\n'.join(lines)
h=hashlib.sha256(table.encode()).hexdigest()
print("table sha256:",h)
ans=inp+'|'+h
print("ANSWER len",len(ans))
open('/home/thinh/ctf/bypassctf/scratch/21/seq14_stateecho_answer.txt','w').write(ans)
