import sys, json, base64, hashlib, zlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq50_carrier_answer.txt').read().strip()+"\n"+open('seq50_exponent_answer.txt').read().strip()
blocks=chain.get_seq(51,prev)
fd={n:d for n,d in blocks[1][1]}
obs=json.loads(fd['observations.json'])
img=base64.b64decode(obs['image'])
term=bytes.fromhex(obs['terminal'])
MARK=b'\x9d\x53\x52'
i=0; recs=[]
while True:
    i=img.find(MARK,i)
    if i<0: break
    if i+3+2+4+16+1<=len(img):
        seq=int.from_bytes(img[i+3:i+5],'big')
        nonce=img[i+5:i+9]
        parent=img[i+9:i+25]
        plen=img[i+25]
        pend=i+26+plen
        if pend+20<=len(img):
            payload=img[i+26:pend]
            digest=img[pend:pend+16]
            crc=img[pend+16:pend+20]
            dcalc=hashlib.sha256(img[i+3:pend]).digest()[:16]
            ccalc=zlib.crc32(img[i+3:pend+16])&0xffffffff
            cstored=int.from_bytes(crc,'big')
            recs.append(dict(pos=i,seq=seq,nonce=nonce,parent=parent,plen=plen,payload=payload,digest=digest,
                             dok=dcalc==digest,cok=ccalc==cstored))
    i+=1
print("marker hits",len(recs),"valid",sum(1 for r in recs if r['dok'] and r['cok']))
valid=[r for r in recs if r['dok'] and r['cok']]
for r in valid:
    print("seq",r['seq'],"pos",r['pos'],"parent",r['parent'].hex()[:12],"digest",r['digest'].hex()[:12],"payload",r['payload'])
zero=b'\x00'*16
byparent={}
for r in valid: byparent.setdefault(r['parent'],[]).append(r)
print("zero-parent records:",len(byparent.get(zero,[])))
cur=zero; chain_=[]; used=set()
while True:
    cands=[r for r in byparent.get(cur,[]) if r['pos'] not in used]
    if not cands: print("DEAD END at",cur.hex()); break
    if len(cands)>1: print("BRANCH at",cur.hex(),"n",len(cands))
    r=cands[0]; used.add(r['pos']); chain_.append(r); cur=r['digest']
    if cur==term: print("REACHED TERMINAL after",len(chain_),"records"); break
msg=b''.join(r['payload'] for r in chain_)
print("msg:",msg)
print("len",len(msg))
print("sha:",hashlib.sha256(msg).hexdigest())
print("want:",obs['answer_sha256'])
print("match:",hashlib.sha256(msg).hexdigest()==obs['answer_sha256'])
open('seq51_trail_answer.txt','w').write(msg.decode())
