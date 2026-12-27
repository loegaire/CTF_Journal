import struct, zlib, hashlib, collections, itertools

IMG='/home/thinh/ctf/bypassctf/artifacts/21/Ashen_Testament.img'
D=open(IMG,'rb').read()
N=len(D)//512
def sec(i): return D[i*512:(i+1)*512]
def xor(a,b): return bytes(x^y for x,y in zip(a,b))
def ham(a,b): return sum(bin(x).count('1') for x in xor(a,b))
OFF={0:4311,1:6340}
TICK0=190000; TSTEP=1200; NSEQ=24

def eval_tick(med,loc):
    if med not in OFF: return None
    ref=loc-OFF[med]
    seq=round((ref-TICK0)/TSTEP)
    if not (0<=seq<NSEQ): return None
    delta=ref-(TICK0+TSTEP*seq)
    return seq,delta

def load_plf():
    recs=[]; repairs=[]
    for i in range(N):
        s=sec(i)
        if s[:4]!=b'PLF2': continue
        med=s[4]; loc=struct.unpack('>I',s[5:9])[0]; frag=s[9:25]
        ev=eval_tick(med,loc)
        if ev and abs(ev[1])<=3:
            recs.append(dict(sec=i,med=med,loc=loc,seq=ev[0],delta=ev[1],frag=frag,rep=False))
            continue
        # try single-byte XOR 0x58 in header bytes 4..8
        found=None
        for off in range(5):
            b=bytearray(s[:9])
            b[4+off]^=0x58
            m2=b[4]; l2=struct.unpack('>I',b[5:9])[0]
            ev2=eval_tick(m2,l2)
            if ev2 and abs(ev2[1])<=3:
                found=(off,m2,l2,ev2); break
        if found:
            off,m2,l2,ev2=found
            repairs.append((i,off,m2,l2,ev2))
            recs.append(dict(sec=i,med=m2,loc=l2,seq=ev2[0],delta=ev2[1],frag=frag,rep=True))
        else:
            print("UNREPAIRED", i, s[:25].hex())
    return recs, repairs

def cluster_seq(recs):
    """Return {seq: [ [variant bytes...], ... ]} where clusters are by hamming<=10."""
    g=collections.defaultdict(list)
    for r in recs: g[r['seq']].append(r)
    out={}
    for seq,rs in g.items():
        clusters=[]
        for r in rs:
            placed=False
            for cl in clusters:
                if ham(cl[0]['frag'], r['frag'])<=10:
                    cl.append(r); placed=True; break
            if not placed:
                clusters.append([r])
        out[seq]=clusters
    return out

def load_hix():
    h=collections.defaultdict(list)
    for i in range(N):
        s=sec(i)
        if s[:4]!=b'HIX2': continue
        seq=struct.unpack('>H',s[4:6])[0]
        h[seq].append(dict(sec=i,seq=seq,tick=struct.unpack('>I',s[6:10])[0],id=s[10:18],prev=s[18:50],sha=s[50:82],s=s))
    return h

def chosen_hix(h):
    ch=[]
    for seq in range(NSEQ):
        if seq<NSEQ-1:
            nxt_prev=set(r['prev'] for r in h[seq+1])
            m=[r for r in h[seq] if r['sha'] in nxt_prev]
            assert len(m)==1,(seq,len(m))
            ch.append(m[0])
        else:
            ch.append(None)
    return ch
