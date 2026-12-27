import re,json,hashlib
from collections import Counter
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_059.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
probes=j['probes']; target=j['target']; sha=j['answer_sha256']
print("nprobes",len(probes),"ntarget",len(target),"sha",sha)
def infer(direction):
    # direction 1: outbits of b=probe[1] from inbits of a=probe[0]
    src=[None]*32; mask=[None]*32; counts=[]
    for i in range(32):
        votes=Counter()
        for a,b in probes:
            if direction==1:
                ob=(b>>i)&1
                for jj in range(32):
                    ib=(a>>jj)&1; votes[(jj,ob^ib)]+=1
            else:
                ob=(a>>i)&1
                for jj in range(32):
                    ib=(b>>jj)&1; votes[(jj,ob^ib)]+=1
        top=votes.most_common(3)
        (jj,m),c=top[0]
        src[i]=jj; mask[i]=m; counts.append((c,top[:3]))
    return src,mask,counts
for direction in (1,2):
    src,mask,counts=infer(direction)
    print("direction",direction,"src",src,"mask bits",mask)
    print("  distinct src",len(set(src)),"counts",[c for c,top in counts])
    # mismatches per probe: invert if direction1: out y -> src x
    if direction==1:
        # check each probe relation ybit i = xbit src[i]^mask
        bad=[]
        for idx,(a,b) in enumerate(probes):
            ok=all((((b>>i)&1) == (((a>>src[i])&1)^mask[i])) for i in range(32))
            if not ok: bad.append(idx)
        print("  bad probes under direction1 exact",len(bad),bad)
    else:
        bad=[]
        for idx,(a,b) in enumerate(probes):
            ok=all((((a>>i)&1) == (((b>>src[i])&1)^mask[i])) for i in range(32))
            if not ok: bad.append(idx)
        print("  bad probes under direction2 exact",len(bad),bad)
# Use direction1 likely; try target variants
def pack_bits(bits): return sum((bits[k]&1)<<k for k in range(32))
for direction in (1,2):
    src,mask,counts=infer(direction)
    if len(set(src))!=32: continue
    bad_idx=[]
    for idx,(a,b) in enumerate(probes):
        if direction==1:
            ok=all((((b>>i)&1)==(((a>>src[i])&1)^mask[i])) for i in range(32))
        else:
            ok=all((((a>>i)&1)==(((b>>src[i])&1)^mask[i])) for i in range(32))
        if not ok: bad_idx.append(idx)
    if len(bad_idx)!=9: print("dir",direction,"unexpected bad count",len(bad_idx)); continue
    # For each target, target may be transformed output (invert) or original input (forward)
    for inv in (True,False):
        bs=[]
        for tval in target:
            if inv:
                # direction1: tval is y output; recover x bits at positions src[i] = ybit_i ^ mask_i
                xb=[0]*32
                for i in range(32):
                    xb[src[i]] = ((tval>>i)&1) ^ mask[i]
            else:
                # tval is x input; apply transform to y bits
                xb=[0]*32
                for i in range(32):
                    xb[i] = ((tval>>src[i])&1) ^ mask[i]
            word=pack_bits(xb)
            bs.append(word.to_bytes(4,'little'))
        msg=b''.join(bs)
        print("dir",direction,"inv",inv,"msg",msg,"sha match",hashlib.sha256(msg).hexdigest()==sha)
        if hashlib.sha256(msg).hexdigest()==sha:
            print("FOUND ANSWER")
            open('bitbus59_answer.txt','wb').write(msg)
