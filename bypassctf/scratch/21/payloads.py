import sys, struct, zlib, hashlib, itertools, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
N=len(D)//512
clean=[]; damaged=[]
for i in range(N):
    s=sec(i)
    if s[:4]!=b'PLF2': continue
    med=s[4]; loc=struct.unpack('>I',s[5:9])[0]; frag=s[9:25]
    ok=zlib.crc32(s[:25])&0xffffffff==struct.unpack('>I',s[25:29])[0]
    rec=dict(sec=i,med=med,loc=loc,frag=frag,ok=ok,seq=None,delta=None)
    if ok:
        rec['seq'],rec['delta']=eval_tick(med,loc)
        clean.append(rec)
    else:
        # repair
        found=None
        for off in range(5):
            b=bytearray(s[:9]); b[4+off]^=0x58
            ev=eval_tick(b[4],struct.unpack('>I',b[5:9])[0])
            if ev and abs(ev[1])<=3: found=(b[4],struct.unpack('>I',b[5:9])[0],ev); break
        if found:
            rec['med_r'],rec['loc_r'],(rec['seq'],rec['delta'])=found
        damaged.append(rec)

g=collections.defaultdict(list)
for r in clean: g[r['seq']].append(r)

# for each damaged record, find its clean 'source' fragment: within same seq (if known) nearest clean frag
for d_ in damaged:
    seq=d_['seq']
    if seq is None:
        # match by fragment to a clean frag (any seq)
        cands=[c for c in clean if ham(c['frag'],d_['frag'])<=10]
        assert len(cands)==1,(d_['sec'],len(cands))
        d_['parent']=cands[0]
    else:
        cands=[c for c in g[seq] if ham(c['frag'],d_['frag'])<=10]
        assert len(cands)==1,(d_['sec'],len(cands))
        d_['parent']=cands[0]
    assert d_['parent']['med']== (d_.get('med_r',d_['med'])), (d_['sec'], d_['parent']['med'], d_['med'], d_.get('med_r'))
    d_['parent'].setdefault('backups',[]).append(d_)

special=collections.defaultdict(list)
for c in clean:
    if 'backups' in c: special[c['seq']].append(c)
print("special counts per seq:", {s:len(v) for s,v in sorted(special.items())})
for s in range(24):
    sp=special[s]
    print("seq",s,"special:", [(c['sec'],c['med'],c['delta'],len(c['backups'])) for c in sp])

# chosen hix chain: 0..22 + sec 425
h=load_hix(); ch=chosen_hix(h); ch[23]=[r for r in h[23] if r['sec']==425][0]
print("\nVerify payload=A|B XOR prev:")
payloads=[]
for seq in range(24):
    r=ch[seq]; sp=special[seq]
    assert len(sp)==2
    found=None
    for a,b in [sp, sp[::-1]]:
        ab=a['frag']+b['frag']
        p=xor(ab, (r['prev']*((len(ab)//32)+1))[:len(ab)])
        if hashlib.sha256(r['s'][4:50]+p).digest()==r['sha']:
            found=(a,b,p); break
    if not found:
        print("seq",seq,"FAIL")
    else:
        a,b,p=found
        payloads.append(p)
        print(f"seq {seq:2d} OK meds {a['med']},{b['med']} deltas {a['delta']:+d},{b['delta']:+d} payload {p.hex()}")
